# 📁 users/utils.py
import hashlib
import time
from datetime import datetime, timedelta
from django.core.cache import cache
from django.utils import timezone
import logging

# Настройка логирования
logger = logging.getLogger('security')


class LoginAttemptTracker:
    """
    Отслеживание попыток входа для защиты от brute-force (ИАФ-03)
    """

    def __init__(self, max_attempts=5, lockout_minutes=15):
        self.max_attempts = max_attempts
        self.lockout_minutes = lockout_minutes
        self.cache_prefix = 'login_attempts_'

    def get_key(self, username, ip):
        """Создание ключа для кэша"""
        # Хэшируем IP для анонимности
        ip_hash = hashlib.sha256(ip.encode()).hexdigest()[:10]
        return f"{self.cache_prefix}{username}_{ip_hash}"

    def add_attempt(self, username, ip):
        """Фиксация неудачной попытки"""
        key = self.get_key(username, ip)
        attempts = cache.get(key, 0)
        attempts += 1
        cache.set(key, attempts, timeout=self.lockout_minutes * 60)

        # Логируем попытку
        logger.warning(f"Failed login attempt for {username} from {ip}. Attempt {attempts}/{self.max_attempts}")

        return attempts

    def is_locked(self, username, ip):
        """Проверка, заблокирован ли пользователь"""
        key = self.get_key(username, ip)
        attempts = cache.get(key, 0)
        return attempts >= self.max_attempts

    def reset_attempts(self, username, ip):
        """Сброс после успешного входа"""
        key = self.get_key(username, ip)
        cache.delete(key)


class PasswordHasherDemo:
    """
    Демонстрация различных алгоритмов хэширования
    (для выполнения задания)
    """

    @staticmethod
    def compare_hashers(password):
        """Сравнение разных алгоритмов"""
        from django.contrib.auth.hashers import (
            make_password, PBKDF2PasswordHasher,
            BCryptPasswordHasher, Argon2PasswordHasher
        )

        results = []

        # PBKDF2 (Django по умолчанию)
        start = time.time()
        pbkdf2_hash = make_password(password, hasher='pbkdf2_sha256')
        pbkdf2_time = time.time() - start
        results.append(('PBKDF2 (Django default)', pbkdf2_hash[:30] + '...', pbkdf2_time))

        # BCrypt
        try:
            start = time.time()
            bcrypt_hash = make_password(password, hasher='bcrypt')
            bcrypt_time = time.time() - start
            results.append(('BCrypt', bcrypt_hash[:30] + '...', bcrypt_time))
        except:
            results.append(('BCrypt', 'Not available', 0))

        # Argon2
        try:
            start = time.time()
            argon2_hash = make_password(password, hasher='argon2')
            argon2_time = time.time() - start
            results.append(('Argon2', argon2_hash[:30] + '...', argon2_time))
        except:
            results.append(('Argon2', 'Not available', 0))

        return results