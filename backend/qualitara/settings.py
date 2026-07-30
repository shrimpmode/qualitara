import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
ALLOWED_HOSTS = ['localhost', '127.0.0.1']

INSTALLED_APPS = [
    'django.contrib.contenttypes',
    'django.contrib.auth',
    'django.contrib.staticfiles',
    'corsheaders',
    'rest_framework',
    'onboarding',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
]

ROOT_URLCONF = 'qualitara.urls'
WSGI_APPLICATION = 'qualitara.wsgi.application'

# Database
DATABASE_URL = os.getenv('DATABASE_URL', 'postgres://qualitara:qualitara_dev@localhost:5432/qualitara')

# Parse DATABASE_URL
import re
db_match = re.match(r'postgres://([^:]+):([^@]+)@([^:]+):(\d+)/(.+)', DATABASE_URL)
if db_match:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': db_match.group(5),
            'USER': db_match.group(1),
            'PASSWORD': db_match.group(2),
            'HOST': db_match.group(3),
            'PORT': db_match.group(4),
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': 'qualitara',
            'USER': 'qualitara',
            'PASSWORD': 'qualitara_dev',
            'HOST': 'localhost',
            'PORT': '5432',
        }
    }

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

REST_FRAMEWORK = {
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
    'DEFAULT_PARSER_CLASSES': [
        'rest_framework.parsers.JSONParser',
    ],
}

STATIC_URL = 'static/'

# CORS for frontend dev
CORS_ALLOWED_ORIGINS = [
    'http://localhost:5173',
]
