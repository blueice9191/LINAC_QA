"""Render authenticated pages into ignored static files for responsive design inspection."""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','config.settings')
import django
django.setup()
from django.test import Client
from django.contrib.auth import get_user_model
client=Client()
client.force_login(get_user_model().objects.get(username='physicist'))
for name,url in [('dashboard','/'),('output','/sessions/1/section/output/'),('report','/sessions/1/report/')]:
    response=client.get(url)
    if response.status_code!=200: raise RuntimeError(f'{url}: {response.status_code}')
    Path('.runtime/'+name+'.html').write_bytes(response.content)
print('Static inspection pages generated from authenticated responses.')
