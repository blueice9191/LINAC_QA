"""Project-local PostgreSQL lifecycle. Does not install a Windows service."""
from pathlib import Path
import json
import secrets
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
runtime = root / '.runtime'
bin_dir = runtime / 'pgsql' / 'bin'
data = runtime / 'pgdata'
operation = sys.argv[1] if len(sys.argv) > 1 else 'start'

def run(name, *args, check=True):
    # pg_ctl launches a persistent child; pipes inherited by it never reach EOF.
    with tempfile.TemporaryFile(mode='w+') as output:
        result = subprocess.run([str(bin_dir / (name + '.exe')), *map(str, args)], stdout=output, stderr=output, text=True)
        output.seek(0)
        result.stdout, result.stderr = output.read(), ''
    if check and result.returncode:
        raise RuntimeError(result.stderr + result.stdout)
    return result

if operation == 'stop':
    print(run('pg_ctl', '-D', data, '-m', 'fast', 'stop', check=False).stdout)
    raise SystemExit()
if not data.exists():
    runtime.mkdir(exist_ok=True)
    pw = secrets.token_urlsafe(32)
    admin_pw = secrets.token_urlsafe(32)
    pwfile = runtime / 'init-password'
    pwfile.write_text(admin_pw)
    try:
        run('initdb', '-D', data, '-U', 'qa_owner', '--pwfile', pwfile, '--encoding=UTF8', '--locale=C', '--auth=scram-sha-256')
    finally:
        pwfile.unlink(missing_ok=True)
    (runtime / 'database.json').write_text(json.dumps({'password': pw, 'owner_password': admin_pw}))
    with (data / 'postgresql.conf').open('a') as f:
        f.write("\nlisten_addresses = '127.0.0.1'\nport = 55432\n")
if run('pg_ctl', '-D', data, 'status', check=False).returncode:
    print(run('pg_ctl', '-D', data, '-l', runtime / 'postgres.log', '-w', 'start').stdout.strip())
import psycopg
from psycopg import sql
local = json.loads((runtime / 'database.json').read_text())
with psycopg.connect(host='127.0.0.1', port=55432, user='qa_owner', password=local['owner_password'], dbname='postgres', autocommit=True) as conn:
    if not conn.execute("SELECT 1 FROM pg_roles WHERE rolname='qa_app'").fetchone():
        conn.execute(sql.SQL('CREATE ROLE qa_app LOGIN CREATEDB PASSWORD {}').format(sql.Literal(local['password'])))
    if not conn.execute("SELECT 1 FROM pg_database WHERE datname='qa_platform'").fetchone():
        conn.execute('CREATE DATABASE qa_platform OWNER qa_app')
print('Local PostgreSQL ready on loopback port 55432.')
