# 📁 hash_comparison.py
"""
Демонстрация различных алгоритмов хэширования
Для практической работы №3 - Задание 2
"""

import hashlib
import bcrypt
import time
import argparse
from passlib.hash import argon2, scrypt
import os


class HashDemonstration:
    """
    Класс для демонстрации различных алгоритмов хэширования
    Соответствует требованию использования bcrypt, Argon2, scrypt, SHA-256, SHA384, SHA512, MD5
    """

    def __init__(self):
        self.results = []

    def test_md5(self, password):
        """MD5 - НЕ ИСПОЛЬЗОВАТЬ! Только для демонстрации"""
        start = time.time()
        hash_result = hashlib.md5(password.encode()).hexdigest()
        duration = time.time() - start

        return {
            'algorithm': 'MD5 (СЛОМАН)',
            'hash': hash_result,
            'time': duration,
            'salt': 'Нет',
            'status': '❌ НЕ БЕЗОПАСЕН'
        }

    def test_sha256(self, password):
        """SHA-256"""
        start = time.time()
        hash_result = hashlib.sha256(password.encode()).hexdigest()
        duration = time.time() - start

        return {
            'algorithm': 'SHA-256',
            'hash': hash_result[:30] + '...',
            'time': duration,
            'salt': 'Нет',
            'status': '⚠️ Не рекомендуется для паролей'
        }

    def test_sha384(self, password):
        """SHA-384"""
        start = time.time()
        hash_result = hashlib.sha384(password.encode()).hexdigest()
        duration = time.time() - start

        return {
            'algorithm': 'SHA-384',
            'hash': hash_result[:30] + '...',
            'time': duration,
            'salt': 'Нет',
            'status': '⚠️ Не рекомендуется для паролей'
        }

    def test_sha512(self, password):
        """SHA-512"""
        start = time.time()
        hash_result = hashlib.sha512(password.encode()).hexdigest()
        duration = time.time() - start

        return {
            'algorithm': 'SHA-512',
            'hash': hash_result[:30] + '...',
            'time': duration,
            'salt': 'Нет',
            'status': '⚠️ Не рекомендуется для паролей'
        }

    def test_bcrypt(self, password):
        """BCrypt - рекомендуется"""
        start = time.time()
        salt = bcrypt.gensalt(rounds=12)
        hash_result = bcrypt.hashpw(password.encode(), salt)
        duration = time.time() - start

        return {
            'algorithm': 'BCrypt',
            'hash': hash_result.decode()[:30] + '...',
            'time': duration,
            'salt': 'Автоматическая (12 раундов)',
            'status': '✅ РЕКОМЕНДУЕТСЯ'
        }

    def test_argon2(self, password):
        """Argon2 - современный стандарт"""
        try:
            start = time.time()
            hash_result = argon2.hash(password)
            duration = time.time() - start

            return {
                'algorithm': 'Argon2',
                'hash': hash_result[:30] + '...',
                'time': duration,
                'salt': 'Автоматическая',
                'status': '✅ РЕКОМЕНДУЕТСЯ'
            }
        except Exception as e:
            return {
                'algorithm': 'Argon2',
                'hash': f'Ошибка: {e}',
                'time': 0,
                'salt': '-',
                'status': '⚠️ Требуется установка: pip install argon2-cffi'
            }

    def test_scrypt(self, password):
        """Scrypt"""
        try:
            start = time.time()
            hash_result = scrypt.hash(password)
            duration = time.time() - start

            return {
                'algorithm': 'Scrypt',
                'hash': hash_result[:30] + '...',
                'time': duration,
                'salt': 'Автоматическая',
                'status': '✅ РЕКОМЕНДУЕТСЯ'
            }
        except Exception as e:
            return {
                'algorithm': 'Scrypt',
                'hash': f'Ошибка: {e}',
                'time': 0,
                'salt': '-',
                'status': '⚠️ Требуется установка: pip install passlib'
            }

    def run_demonstration(self, password="MySecurePassword123!"):
        """Запуск полной демонстрации"""
        print("=" * 80)
        print("ДЕМОНСТРАЦИЯ АЛГОРИТМОВ ХЭШИРОВАНИЯ ПАРОЛЕЙ")
        print("=" * 80)
        print(f"Тестовый пароль: {password}\n")

        tests = [
            self.test_md5,
            self.test_sha256,
            self.test_sha384,
            self.test_sha512,
            self.test_bcrypt,
            self.test_argon2,
            self.test_scrypt
        ]

        results = []
        for test in tests:
            result = test(password)
            results.append(result)

            print(f"\n{result['algorithm']}:")
            print(f"  Статус: {result['status']}")
            print(f"  Хэш: {result['hash']}")
            print(f"  Время: {result['time']:.6f} сек")
            print(f"  Соль: {result['salt']}")

        print("\n" + "=" * 80)
        print("АНАЛИЗ СКОРОСТИ (чем медленнее, тем безопаснее)")
        print("=" * 80)

        # Сортируем по времени (без учета ошибок)
        valid_results = [r for r in results if r['time'] > 0]
        valid_results.sort(key=lambda x: x['time'])

        fastest = valid_results[0]['time']

        for r in valid_results:
            ratio = r['time'] / fastest
            print(f"{r['algorithm']:15} : {r['time']:.6f} сек (в {ratio:.1f} раз медленнее)")

        print("\n" + "=" * 80)
        print("ВЫВОДЫ:")
        print("=" * 80)
        print("""
✅ BCrypt, Argon2, Scrypt:
   - Медленные (защита от перебора)
   - Автоматическая соль
   - Рекомендуются для хранения паролей

❌ MD5, SHA-256, SHA-384, SHA-512:
   - Слишком быстрые (уязвимы к brute-force)
   - Нет автоматической соли
   - НЕ РЕКОМЕНДУЮТСЯ для паролей

📌 В проекте TEZ KET используется Django с PBKDF2, 
   что соответствует современным стандартам безопасности.
        """)


def main():
    parser = argparse.ArgumentParser(description='Демонстрация хэш-функций')
    parser.add_argument('--password', type=str, default='MySecurePassword123!',
                        help='Тестовый пароль')

    args = parser.parse_args()

    demo = HashDemonstration()
    demo.run_demonstration(args.password)


if __name__ == "__main__":
    main()