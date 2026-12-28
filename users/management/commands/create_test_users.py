from django.core.management.base import BaseCommand
from users.models import CustomUser
from trips.models import Trip
from django.utils import timezone
from datetime import timedelta
import random


class Command(BaseCommand):
    help = 'Создает тестовых пользователей и поездки'

    def handle(self, *args, **kwargs):
        # Создаем тестовых пользователей
        users_data = [
            {'username': 'driver1', 'email': 'driver1@example.com', 'user_type': 'driver', 'password': 'driver123'},
            {'username': 'driver2', 'email': 'driver2@example.com', 'user_type': 'driver', 'password': 'driver123'},
            {'username': 'passenger1', 'email': 'passenger1@example.com', 'user_type': 'passenger',
             'password': 'passenger123'},
            {'username': 'passenger2', 'email': 'passenger2@example.com', 'user_type': 'passenger',
             'password': 'passenger123'},
            {'username': 'passenger3', 'email': 'passenger3@example.com', 'user_type': 'passenger',
             'password': 'passenger123'},
        ]

        created_users = []
        for user_data in users_data:
            if not CustomUser.objects.filter(username=user_data['username']).exists():
                user = CustomUser.objects.create_user(
                    username=user_data['username'],
                    email=user_data['email'],
                    user_type=user_data['user_type'],
                    password=user_data['password']
                )
                created_users.append(user)
                self.stdout.write(self.style.SUCCESS(f'Создан пользователь: {user.username}'))

        # Создаем тестовые поездки
        if created_users:
            drivers = [user for user in created_users if user.user_type == 'driver']
            if drivers:
                cities = ['Бишкек', 'Ош', 'Каракол', 'Нарын', 'Талас', 'Джалал-Абад', 'Баткен']

                for i, driver in enumerate(drivers[:2]):  # Берем только первых двух водителей
                    for j in range(3):  # По 3 поездки на каждого водителя
                        origin = random.choice(cities)
                        destination = random.choice([city for city in cities if city != origin])

                        trip = Trip.objects.create(
                            driver=driver,
                            origin=origin,
                            destination=destination,
                            date=timezone.now().date() + timedelta(days=random.randint(1, 14)),
                            time=timezone.now().time().replace(hour=random.randint(8, 18), minute=0),
                            price=random.randint(200, 1000),
                            available_seats=random.randint(1, 4),
                            car_model=f'Car Model {i + 1}',
                            car_color=random.choice(['Красный', 'Синий', 'Черный', 'Белый']),
                            car_number=f'01{i + 1}ABC{j + 1:03d}',
                            description=f'Комфортная поездка из {origin} в {destination}. Кондиционер, музыка.'
                        )
                        self.stdout.write(self.style.SUCCESS(f'Создана поездка: {origin} → {destination}'))

        self.stdout.write(self.style.SUCCESS('Тестовые данные успешно созданы!'))
        self.stdout.write('=' * 50)
        self.stdout.write('Тестовые аккаунты для входа:')
        self.stdout.write('Водитель: driver1 / driver123')
        self.stdout.write('Пассажир: passenger1 / passenger123')
        self.stdout.write('=' * 50)