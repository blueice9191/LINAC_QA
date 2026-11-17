"""Download official EDB portable PostgreSQL binaries into ignored local runtime."""
from pathlib import Path
import re
import urllib.request
import zipfile

root = Path(__file__).resolve().parents[1] / '.runtime'
root.mkdir(exist_ok=True)
page = urllib.request.urlopen('https://www.enterprisedb.com/download-postgresql-binaries').read().decode()
links = re.findall(r'Version\s*(?:<!-- -->)?17\.[0-9]+.*?href="(https://sbp\.enterprisedb\.com/getfile\.jsp\?fileid=[0-9]+)"[^>]*><img alt="Windows x86-64"', page)
if not links:
    raise SystemExit('No PostgreSQL 17 Windows binary URL found on official download page')
url = links[0]
print('Downloading', url, flush=True)
archive = root / 'postgres.zip'
urllib.request.urlretrieve(url, archive)
with zipfile.ZipFile(archive) as z:
    selected = [n for n in z.namelist() if n.startswith(('pgsql/bin/', 'pgsql/lib/', 'pgsql/share/'))]
    z.extractall(root, members=selected)
print('Portable PostgreSQL extracted', flush=True)
