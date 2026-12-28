from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from .forms import CustomUserCreationForm, UserProfileForm, CustomAuthenticationForm
from .models import CustomUser
from .utils import LoginAttemptTracker, logger
from django.core.cache import cache
import hashlib
import json

# Создаем трекер попыток входа
# ✅ Правильно: создаем ОДИН экземпляр для всего приложения
login_tracker = LoginAttemptTracker(max_attempts=5, lockout_minutes=15)


def get_client_ip(request):
    """Получение реального IP пользователя"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def register(request):
    """Регистрация нового пользователя"""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.username}! Регистрация прошла успешно.')

            # Логирование регистрации
            logger.info(f"New user registered: {user.username} from {get_client_ip(request)}")

            return redirect('home')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = CustomUserCreationForm()

    return render(request, 'users/register.html', {'form': form})


def user_login(request):
    """Вход с защитой от brute-force и логированием (ИАФ-03, АЛ-01)"""
    if request.user.is_authenticated:
        return redirect('home')

    ip = get_client_ip(request)

    if request.method == 'POST':
        form = CustomAuthenticationForm(data=request.POST)
        username = request.POST.get('username', '')
        # 🔍 ОТЛАДКА - добавить эти строки
        key = login_tracker.get_key(username, ip)
        attempts = cache.get(key, 0)
        locked = login_tracker.is_locked(username, ip)
        print(f"\n🔍 DEBUG =====")
        print(f"Username: {username}")
        print(f"IP: {ip}")
        print(f"Key: {key}")
        print(f"Attempts in cache: {attempts}")
        print(f"Is locked: {locked}")
        print(f"Max attempts: {login_tracker.max_attempts}")
        print(f"============\n")

        # Проверка на блокировку
        if login_tracker.is_locked(username, ip):
            messages.error(request, 'Слишком много попыток входа. Попробуйте через 15 минут.')
            logger.warning(f"Blocked login attempt for {username} from {ip}")
            return render(request, 'users/login.html', {'form': form})
        if locked:
            messages.error(request, 'Слишком много попыток входа. Попробуйте через 15 минут.')
            logger.warning(f"Blocked login attempt for {username} from {ip}")
            return render(request, 'users/login.html', {'form': form})
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)

            if user is not None:
                login(request, user)
                login_tracker.reset_attempts(username, ip)

                # Логирование успешного входа (АЛ-01)
                logger.info(f"Successful login: {username} from {ip}")
                messages.success(request, f'Добро пожаловать, {user.username}!')

                # Обновление сессии (ИАФ-04)
                request.session.set_expiry(86400)  # 24 часа

                next_url = request.GET.get('next', 'home')
                return redirect(next_url)
            else:
                # Фиксируем неудачную попытку
                attempts = login_tracker.add_attempt(username, ip)
                remaining = login_tracker.max_attempts - attempts
                messages.error(request, f'Неверное имя пользователя или пароль. Осталось попыток: {remaining}')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = CustomAuthenticationForm()

    return render(request, 'users/login.html', {'form': form})


@login_required
def user_logout(request):
    """Выход из системы"""
    username = request.user.username
    logout(request)
    messages.success(request, 'Вы успешно вышли из системы.')
    logger.info(f"User logged out: {username}")
    return redirect('home')


@login_required
def profile(request):
    """Личный кабинет с защитой данных"""
    user = request.user

    # Проверка доступа (УД-03)
    if request.GET.get('user_id') and request.GET.get('user_id') != str(user.id):
        logger.warning(f"Unauthorized profile access attempt by {user.username}")
        return HttpResponseForbidden("Доступ запрещен")

    # Статистика пользователя
    from trips.models import Trip, Booking

    trips_as_driver = Trip.objects.filter(driver=user).count()
    bookings_as_passenger = Booking.objects.filter(passenger=user).count()
    total_spent = sum(booking.total_price for booking in Booking.objects.filter(passenger=user))

    context = {
        'user': user,
        'trips_as_driver': trips_as_driver,
        'bookings_as_passenger': bookings_as_passenger,
        'total_spent': total_spent,
    }
    return render(request, 'users/profile.html', context)


@login_required
def edit_profile(request):
    """Редактирование профиля"""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль успешно обновлен!')
            logger.info(f"Profile updated: {request.user.username}")
            return redirect('profile')
    else:
        form = UserProfileForm(instance=request.user)

    return render(request, 'users/edit_profile.html', {'form': form})


def user_list(request):
    """Список пользователей"""
    users = CustomUser.objects.filter(is_active=True).exclude(is_superuser=True)

    # Фильтрация по типу пользователя
    user_type = request.GET.get('user_type')
    if user_type in ['driver', 'passenger']:
        users = users.filter(user_type=user_type)

    context = {
        'users': users,
        'user_type': user_type,
    }
    return render(request, 'users/user_list.html', context)


def user_detail(request, username):
    """Детальная информация о пользователе"""
    user = CustomUser.objects.get(username=username)

    # Поездки пользователя как водителя
    from trips.models import Trip
    trips_as_driver = Trip.objects.filter(driver=user).order_by('-date')[:5]

    context = {
        'profile_user': user,
        'trips_as_driver': trips_as_driver,
    }
    return render(request, 'users/user_detail.html', context)