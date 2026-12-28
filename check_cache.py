# check_cache.py
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tez_ket.settings')
django.setup()

from django.core.cache import cache
from users.utils import LoginAttemptTracker

# Проверка кэша
print("=" * 50)
print("ПРОВЕРКА КЭША")
print("=" * 50)

# Тест 1: Базовая работа кэша
cache.set('test_key', 'test_value', timeout=30)
value = cache.get('test_key')
print(f"Тест кэша: {'✅ РАБОТАЕТ' if value == 'test_value' else '❌ НЕ РАБОТАЕТ'}")

# Тест 2: Проверка LoginAttemptTracker
tracker = LoginAttemptTracker(max_attempts=5, lockout_minutes=15)
test_ip = '127.0.0.1'
test_user = 'testuser'

print(f"\nТест LoginAttemptTracker:")
print(f"max_attempts: {tracker.max_attempts}")
print(f"lockout_minutes: {tracker.lockout_minutes}")

# Симулируем попытки
for i in range(6):
    attempts = tracker.add_attempt(test_user, test_ip)
    locked = tracker.is_locked(test_user, test_ip)
    print(f"Попытка {i+1}: attempts={attempts}, locked={locked}")

# Очистка
tracker.reset_attempts(test_user, test_ip)
print("\nПосле сброса:")
print(f"locked: {tracker.is_locked(test_user, test_ip)}")