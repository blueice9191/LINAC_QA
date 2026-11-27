from pathlib import Path
import json
import os
import secrets
BASE_DIR = Path(__file__).resolve().parent.parent
RUNTIME = BASE_DIR / '.runtime'
WORKBOOK_TEMPLATE_ROOT = Path(os.environ.get('WORKBOOK_TEMPLATE_ROOT',str(BASE_DIR/'AllSites')))
WORKBOOK_ARCHIVE_ROOT = os.environ.get('WORKBOOK_ARCHIVE_ROOT') or None
DATA_UPLOAD_MAX_NUMBER_FIELDS = 21000  # Bounded 5,000-field preparation review (4 controls per new field).
RUNTIME.mkdir(exist_ok=True)
secret_file = RUNTIME / 'django-secret'
if not secret_file.exists():
    secret_file.write_text(secrets.token_urlsafe(64), encoding='utf-8')
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY') or secret_file.read_text(encoding='utf-8')
DEBUG = os.environ.get('DJANGO_DEBUG', '1') == '1'
ALLOWED_HOSTS = ['127.0.0.1', 'localhost', 'testserver']
INSTALLED_APPS = ['django.contrib.auth', 'django.contrib.contenttypes', 'django.contrib.sessions', 'django.contrib.messages', 'django.contrib.staticfiles', 'qa']
MIDDLEWARE = ['django.middleware.security.SecurityMiddleware', 'django.contrib.sessions.middleware.SessionMiddleware', 'django.middleware.common.CommonMiddleware', 'django.middleware.csrf.CsrfViewMiddleware', 'django.contrib.auth.middleware.AuthenticationMiddleware', 'django.contrib.messages.middleware.MessageMiddleware', 'django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF = 'config.urls'
TEMPLATES = [{'BACKEND': 'django.template.backends.django.DjangoTemplates', 'DIRS': [BASE_DIR / 'templates'], 'APP_DIRS': True, 'OPTIONS': {'context_processors': ['django.template.context_processors.request', 'django.contrib.auth.context_processors.auth', 'django.contrib.messages.context_processors.messages', 'qa.branding.context']}}]
WSGI_APPLICATION = 'config.wsgi.application'
local = json.loads((RUNTIME / 'database.json').read_text()) if (RUNTIME / 'database.json').exists() else {}
DATABASES = {'default': {'ENGINE': 'django.db.backends.postgresql', 'NAME': os.environ.get('PGDATABASE', 'qa_platform'), 'USER': os.environ.get('PGUSER', 'qa_app'), 'PASSWORD': os.environ.get('PGPASSWORD', local.get('password', '')), 'HOST': os.environ.get('PGHOST', '127.0.0.1'), 'PORT': os.environ.get('PGPORT', '55432')}}
AUTH_PASSWORD_VALIDATORS = [{'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'}, {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'}, {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'}, {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'}]
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'America/New_York'
USE_I18N = True
USE_TZ = True
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/accounts/login/'
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
X_FRAME_OPTIONS = 'DENY'

LOCAL_EXCEL_OPEN = os.environ.get('LOCAL_EXCEL_OPEN','1') == '1'
