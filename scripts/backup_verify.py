"""Back up local database and verify it by restoring into a new disposable database."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os
import subprocess
import uuid
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
import psycopg
from psycopg import sql

root = Path(__file__).resolve().parents[1]
runtime = root / '.runtime'
creds = json.loads((runtime/'database.json').read_text())
env = os.environ.copy()
env.update(PGHOST='127.0.0.1',PGPORT='55432',PGUSER='qa_owner',PGPASSWORD=creds['owner_password'])
destination = runtime/'backups'
destination.mkdir(exist_ok=True)
archive = destination/(datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:6] + '.dump')
bin_dir = runtime/'pgsql/bin'
def run(exe,*args):
    subprocess.run([str(bin_dir/(exe+'.exe')),*map(str,args)],env=env,check=True,capture_output=True)
def connect(database):
    return psycopg.connect(host=env['PGHOST'],port=env['PGPORT'],user=env['PGUSER'],password=env['PGPASSWORD'],dbname=database,autocommit=True)
def digest(database):
    with connect(database) as c:
        tables=[r[0] for r in c.execute("SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename")]
        return {t:hashlib.sha256(json.dumps(c.execute(sql.SQL('SELECT row_to_json(t) FROM {} t ORDER BY row_to_json(t)::text').format(sql.Identifier(t))).fetchall(),default=str,sort_keys=True).encode()).hexdigest() for t in tables}

def verify_workbooks(database):
    with connect(database) as c:
        if not c.execute("SELECT to_regclass('public.qa_workbooktemplateversion')").fetchone()[0]:return 0,None
        rows=c.execute('SELECT relative_path,sha256,size FROM qa_workbooktemplateversion ORDER BY id').fetchall()
        if c.execute("SELECT to_regclass('public.qa_workbookqarevision')").fetchone()[0]:
            rows+=c.execute('SELECT relative_path,sha256,size FROM qa_workbookqarevision ORDER BY id').fetchall()
        for table in ['qa_historicalworkbookimport','qa_preparationsource','qa_preparedworkbook','qa_savedreportsource','qa_organizationbranding']:
            if c.execute('SELECT to_regclass(%s)',('public.'+table,)).fetchone()[0]:
                rows+=c.execute(sql.SQL("SELECT relative_path,sha256,size FROM {} WHERE relative_path <> '' ORDER BY id").format(sql.Identifier(table))).fetchall()
        if c.execute("SELECT to_regclass('public.qa_legacyworkbookarchive')").fetchone()[0]:
            rows+=c.execute("SELECT data->>'relative_path', data->>'sha256', (data->>'size')::bigint FROM qa_legacyworkbookarchive WHERE kind='revision' ORDER BY id").fetchall()
        if c.execute("SELECT column_name FROM information_schema.columns WHERE table_name='qa_workbooktemplate' AND column_name='working_path'").fetchone():
            master_working=c.execute('SELECT working_path FROM qa_workbooktemplate WHERE working_path IS NOT NULL ORDER BY id').fetchall()
        else:master_working=[]
        has_working=c.execute("SELECT column_name FROM information_schema.columns WHERE table_name='qa_workbookqarecord' AND column_name='working_path'").fetchone()
        working=c.execute('SELECT working_path FROM qa_workbookqarecord WHERE working_path IS NOT NULL ORDER BY id').fetchall() if has_working else []
        book_folders=c.execute('SELECT relative_folder FROM qa_qabook ORDER BY id').fetchall() if c.execute("SELECT to_regclass('public.qa_qabook')").fetchone()[0] else []
        dicom_jobs=c.execute('SELECT j.id,j.state,j.pdf_sha256,r.working_path FROM qa_dicomanalysis j JOIN qa_workbookqarecord r ON r.id=j.record_id').fetchall() if c.execute("SELECT to_regclass('public.qa_dicomanalysis')").fetchone()[0] else []
    file_root=Path(os.environ.get('WORKBOOK_TEMPLATE_ROOT',str(root/'AllSites'))).resolve()
    for job,state,pdf_hash,working_path in dicom_jobs:
        if state=='running':raise RuntimeError('Wait for DICOM analysis to finish before taking a consistent backup.')
        parent=Path(working_path).parent
        artifact=file_root/parent/('DICOM_'+job.hex)
        if artifact.is_symlink() or artifact.is_junction() or not artifact.resolve().is_relative_to(file_root):raise RuntimeError('Unsafe DICOM artifact backup path.')
        if state=='complete' and not (artifact/'results.json').is_file():raise RuntimeError('Completed DICOM source provenance is missing.')
        if artifact.exists():
            for path in sorted(artifact.rglob('*')):
                if path.is_symlink() or path.is_junction() or not path.resolve().is_relative_to(file_root):raise RuntimeError('Unsafe DICOM artifact backup path.')
                if path.is_file():
                    data=path.read_bytes();rows.append((path.relative_to(file_root).as_posix(),hashlib.sha256(data).hexdigest(),len(data)))
        if state=='complete':
            pdf=parent/('DICOM_Report_'+job.hex+'.pdf');data=(file_root/pdf).read_bytes()
            if hashlib.sha256(data).hexdigest()!=pdf_hash:raise RuntimeError('DICOM PDF integrity check failed.')
            rows.append((pdf.as_posix(),pdf_hash,len(data)))
    for (relative,) in working+master_working:
        path=(file_root/relative).resolve()
        if not path.is_relative_to(file_root):raise RuntimeError('Working path escapes storage.')
        before=path.stat();data=path.read_bytes();after=path.stat()
        if (before.st_mtime_ns,before.st_size)!=(after.st_mtime_ns,after.st_size):raise RuntimeError('Excel is saving a working file; retry backup after saving.')
        rows.append((relative,hashlib.sha256(data).hexdigest(),len(data)))
    file_archive=archive.with_suffix('.workbooks.zip')
    manifest=[]
    directories=[relative for (relative,) in book_folders]
    with ZipFile(file_archive,'w',compression=ZIP_DEFLATED) as output:
        for relative in directories:
            if not (file_root/relative).resolve().is_relative_to(file_root):raise RuntimeError('Book folder escapes configured storage.')
            output.writestr(relative.rstrip('/')+'/',b'')
        output.writestr('_directories.json',json.dumps(directories))
        for relative,expected,size in rows:
            path=(file_root/relative).resolve()
            if not path.is_relative_to(file_root):raise RuntimeError('Workbook path escapes configured storage.')
            data=path.read_bytes()
            if len(data)!=size or hashlib.sha256(data).hexdigest()!=expected:
                raise RuntimeError('A retained workbook is missing or changed; file backup is not verified.')
            output.writestr(relative,data);manifest.append({'path':relative,'sha256':expected,'size':size,'mtime_ns':path.stat().st_mtime_ns})
        output.writestr('_manifest.json',json.dumps(manifest,indent=2))
    with TemporaryDirectory(prefix='qa_file_restore_',dir=runtime) as temporary_files,ZipFile(file_archive) as saved:
        restore_root=Path(temporary_files).resolve()
        for relative in directories:
            folder=(restore_root/relative).resolve()
            if not folder.is_relative_to(restore_root):raise RuntimeError('Book folder escapes restore root.')
            folder.mkdir(parents=True,exist_ok=True)
            if not folder.is_dir():raise RuntimeError('Book folder restore failed.')
        for item in manifest:
            target=(restore_root/item['path']).resolve()
            if not target.is_relative_to(restore_root):raise RuntimeError('Unsafe workbook restore path.')
            target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(saved.read(item['path']))
            os.utime(target,ns=(item['mtime_ns'],item['mtime_ns']))
            if target.stat().st_mtime_ns!=item['mtime_ns']:raise RuntimeError('Restored modification time differs from the source.')
            if hashlib.sha256(target.read_bytes()).hexdigest()!=item['sha256']:
                raise RuntimeError('Restored workbook file differs from the saved revision.')
    return len(rows),file_archive
run('pg_dump','--format=custom','--file',archive,'qa_platform')
temporary = 'qa_restore_check_' + uuid.uuid4().hex[:12]
with connect('postgres') as admin:
    admin.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(temporary)))
    try:
        run('pg_restore','--no-owner','--dbname',temporary,archive)
        original,restored = digest('qa_platform'),digest(temporary)
        if original != restored:
            raise RuntimeError('Restore differs from source; do not edit records during verification.')
        file_count,file_archive=verify_workbooks(temporary)
        print(f'Backup and isolated restore verified across {len(original)} tables. Saved {archive.name}.')
        if file_archive:print(f'{file_count} managed files backed up and restored with matching hashes in {file_archive.name}.')
    finally:
        # Only the fresh database created above can be dropped by this script.
        admin.execute(sql.SQL('DROP DATABASE {}').format(sql.Identifier(temporary)))
