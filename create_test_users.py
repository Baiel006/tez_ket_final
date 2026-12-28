import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tez_ket.settings')
django.setup()

from users.models import CustomUser
from trips.models import Trip, Booking
from django.utils import timezone
from datetime import timedelta


def create_test_users():
    # Удаляем существующих тестовых пользователей (кроме суперпользователя)
    test_users = ['driver1', 'driver2', 'passenger1', 'passenger2', 'passenger3', 'test_driver', 'test_passenger']
    CustomUser.objects.filter(username__in=test_users).delete()

    # Создаем тестовых водителей
    driver1 = CustomUser.objects.create_user(
        username='driver1',
        email='driver1@example.com',
        password='Driver123!',
        user_type='driver',
        phone_number='+996 555 111111',
        first_name='Айбек',
        last_name='Алиев'
    )

    driver2 = CustomUser.objects.create_user(
        username='driver2',
        email='driver2@example.com',
        password='Driver123!',
        user_type='driver',
        phone_number='+996 555 222222',
        first_name='Эрлан',
        last_name='Касымов'
    )

    # Создаем тестовых пассажиров
    passenger1 = CustomUser.objects.create_user(
        username='passenger1',
        email='passenger1@example.com',
        password='Passenger123!',
        user_type='passenger',
        phone_number='+996 555 333333',
        first_name='Айгуль',
        last_name='Султанова'
    )

    passenger2 = CustomUser.objects.create_user(
        username='passenger2',
        email='passenger2@example.com',
        password='Passenger123!',
        user_type='passenger',
        phone_number='+996 555 444444',
        first_name='Данияр',
        last_name='Оморов'
    )

    passenger3 = CustomUser.objects.create_user(
        username='passenger3',
        email='passenger3@example.com',
        password='Passenger123!',
        user_type='passenger',
        phone_number='+996 555 555555',
        first_name='Мээрим',
        last_name='Жумабаева'
    )

    # Простые тестовые аккаунты
    test_driver = CustomUser.objects.create_user(
        username='test_driver',
        email='driver@tezket.test',
        password='TezKet2025!',
        user_type='driver',
        phone_number='+996 700 123456'
    )

    test_passenger = CustomUser.objects.create_user(
        username='test_passenger',
        email='passenger@tezket.test',
        password='TezKet2025!',
        user_type='passenger',
        phone_number='+996 700 654321'
    )

    print("✅ Созданы тестовые пользователи:")
    print(f"   Водители: {driver1.username}, {driver2.username}, {test_driver.username}")
    print(
        f"   Пассажиры: {passenger1.username}, {passenger2.username}, {passenger3.username}, {test_passenger.username}")
    print("   Пароли для всех: TezKet2025! (кроме driver1/passenger1 - Driver123!/Passenger123!)")

    # Создаем тестовые поездки
    create_test_trips(driver1, driver2, test_driver)

    print("\n✅ Тестовые данные созданы успешно!")


def create_test_trips(driver1, driver2, test_driver):
    # Удаляем старые тестовые поездки
    Trip.objects.filter(driver__in=[driver1, driver2, test_driver]).delete()

    today = timezone.now().date()

    # Поездка 1: Бишкек → Ош
    trip1 = Trip.objects.create(
        driver=driver1,
        origin='Бишкек',
        destination='Ош',
        date=today + timedelta(days=1),
        time='08:00',
        price=500,
        available_seats=3,
        car_model='Toyota Camry',
        car_color='Серый',
        car_number='01KG123ABC',
        description='Комфортабельная поездка. Есть кондиционер, можно взять багаж. Останавливаемся на обед.'
    )

    # Поездка 2: Бишкек → Каракол
    trip2 = Trip.objects.create(
        driver=driver2,
        origin='Бишкек',
        destination='Каракол',
        date=today + timedelta(days=2),
        time='07:30',
        price=450,
        available_seats=2,
        car_model='Honda CR-V',
        car_color='Черный',
        car_number='01KG456DEF',
        description='Прямой рейс до Каракола. В машине есть зарядки для телефонов.'
    )

    # Поездка 3: Ош → Джалал-Абад
    trip3 = Trip.objects.create(
        driver=test_driver,
        origin='Ош',
        destination='Джалал-Абад',
        date=today + timedelta(days=1),
        time='14:00',
        price=200,
        available_seats=4,
        car_model='Hyundai Accent',
        car_color='Белый',
        car_number='02KG789GHI',
        description='Ежедневная поездка. Удобный график.'
    )

    # Поездка 4: Бишкек → Нарын
    trip4 = Trip.objects.create(
        driver=driver1,
        origin='Бишкек',
        destination='Нарын',
        date=today + timedelta(days=3),
        time='09:00',
        price=400,
        available_seats=2,
        car_model='Toyota RAV4',
        car_color='Синий',
        car_number='01KG321JKL',
        description='Путешествие по живописным местам. Можно сделать остановки для фото.'
    )

    # Поездка 5: Бишкек → Талас
    trip5 = Trip.objects.create(
        driver=test_driver,
        origin='Бишкек',
        destination='Талас',
        date=today + timedelta(days=2),
        time='10:30',
        price=350,
        available_seats=3,
        car_model='Kia Sportage',
        car_color='Красный',
        car_number='01KG654MNO',
        description='Быстрая и комфортная поездка.'
    )

    print(f"✅ Создано {Trip.objects.count()} тестовых поездок")

    # Создаем тестовые бронирования
    create_test_bookings(trip1, trip2)


def create_test_bookings(trip1, trip2):
    # Получаем пользователей
    passenger1 = CustomUser.objects.get(username='passenger1')
    passenger2 = CustomUser.objects.get(username='passenger2')
    passenger3 = CustomUser.objects.get(username='passenger3')
    test_passenger = CustomUser.objects.get(username='test_passenger')

    # Создаем бронирования
    Booking.objects.create(
        trip=trip1,
        passenger=passenger1,
        seats=1,
        total_price=500,
        status='confirmed',
        notes='Заберу на автовокзале'
    )

    Booking.objects.create(
        trip=trip1,
        passenger=passenger2,
        seats=2,
        total_price=1000,
        status='confirmed',
        notes='Двое взрослых'
    )

    Booking.objects.create(
        trip=trip2,
        passenger=passenger3,
        seats=1,
        total_price=450,
        status='pending',
        notes='Можно ли взять небольшой чемодан?'
    )

    Booking.objects.create(
        trip=trip2,
        passenger=test_passenger,
        seats=1,
        total_price=450,
        status='confirmed',
        notes='Буду ждать у входа в ТЦ'
    )

    print(f"✅ Создано {Booking.objects.count()} тестовых бронирований")


if __name__ == '__main__':
    create_test_users()