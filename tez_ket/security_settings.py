# 📁 tez_ket/security_settings.py
"""
Дополнительные настройки безопасности
Соответствует требованиям ТЗ: ЗД-01, ЗД-02, ЗД-03
"""

import os
from pathlib import Path

# Базовая директория
BASE_DIR = Path(__file__).resolve().parent.parent

# Безопасность паролей (ЗД-02)
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.Argon2PasswordHasher',    # Argon2 - современный стандарт
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',    # PBKDF2 - используется по умолчанию
    'django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher',
    'django.contrib.auth.hashers.BCryptPasswordHasher',    # BCrypt
    'django.contrib.auth.hashers.ScryptPasswordHasher',    # Scrypt
]

# HTTPS настройки (ЗД-01)
if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

# Настройки сессии (ИАФ-04)
SESSION_COOKIE_AGE = 86400  # 24 часа
SESSION_SAVE_EVERY_REQUEST = True
SESSION_EXPIRE_AT_BROWSER_CLOSE = False

# CSRF защита
CSRF_COOKIE_HTTPONLY = True
CSRF_USE_SESSIONS = True

# XSS защита
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'

# Логирование (АЛ-01, АЛ-02)
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'security': {
            'format': '[SECURITY] {levelname} {asctime} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': os.path.join(BASE_DIR, 'logs/security.log'),
            'formatter': 'security',
        },
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'security': {
            'handlers': ['file', 'console'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}