"""Back up local database and verify it by restoring into a new disposable database."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os
import subprocess
import uuid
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
run('pg_dump','--format=custom','--file',archive,'qa_platform')
temporary = 'qa_restore_check_' + uuid.uuid4().hex[:12]
with connect('postgres') as admin:
    admin.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(temporary)))
    try:
        run('pg_restore','--no-owner','--dbname',temporary,archive)
        original,restored = digest('qa_platform'),digest(temporary)
        if original != restored:
            raise RuntimeError('Restore differs from source; do not edit records during verification.')
        print(f'Backup and isolated restore verified across {len(original)} tables. Saved {archive.name}.')
    finally:
        # Only the fresh database created above can be dropped by this script.
        admin.execute(sql.SQL('DROP DATABASE {}').format(sql.Identifier(temporary)))
