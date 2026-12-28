from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.db.models import Q
from django.db import models
from django.utils import timezone
from .models import Trip, Booking, Review
from .forms import TripForm, BookingForm, ReviewForm
from datetime import datetime

# Получаем модель пользователя
User = get_user_model()


def home(request):
    """Главная страница с ближайшими поездками"""
    upcoming_trips = Trip.objects.filter(
        date__gte=timezone.now().date()
    ).order_by('date', 'time')[:10]

    context = {
        'upcoming_trips': upcoming_trips,
    }
    return render(request, 'trips/home.html', context)


@login_required
def create_trip(request):
    """Создание новой поездки"""
    if request.method == 'POST':
        form = TripForm(request.POST)
        if form.is_valid():
            trip = form.save(commit=False)
            trip.driver = request.user
            trip.save()
            messages.success(request, 'Поездка успешно создана!')
            return redirect('trip_detail', trip_id=trip.id)
    else:
        form = TripForm()

    context = {
        'form': form,
    }
    return render(request, 'trips/create_trip.html', context)


def search_trips(request):
    """Поиск поездок"""
    query = request.GET.get('q', '')
    date_filter = request.GET.get('date', '')
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')

    # Базовый запрос - только будущие поездки
    trips = Trip.objects.filter(date__gte=timezone.now().date())

    # Применяем фильтры
    if query:
        trips = trips.filter(
            Q(origin__icontains=query) | Q(destination__icontains=query)
        )

    if date_filter:
        try:
            date_obj = datetime.strptime(date_filter, '%Y-%m-%d').date()
            trips = trips.filter(date=date_obj)
        except ValueError:
            pass

    if min_price:
        try:
            trips = trips.filter(price__gte=float(min_price))
        except ValueError:
            pass

    if max_price:
        try:
            trips = trips.filter(price__lte=float(max_price))
        except ValueError:
            pass

    context = {
        'trips': trips,
        'query': query,
        'date_filter': date_filter,
    }
    return render(request, 'trips/search.html', context)


def trip_detail(request, trip_id):
    """Детальная информация о поездке"""
    trip = get_object_or_404(Trip, id=trip_id)

    # Проверяем, является ли текущий пользователь участником поездки
    user_is_participant = False
    if request.user.is_authenticated:
        user_is_participant = (request.user == trip.driver or
                               Booking.objects.filter(
                                   trip=trip,
                                   passenger=request.user,
                                   status__in=['confirmed', 'completed']
                               ).exists())

    context = {
        'trip': trip,
        'user_is_participant': user_is_participant,
    }
    return render(request, 'trips/trip_detail.html', context)


@login_required
def book_trip(request, trip_id):
    """Бронирование поездки"""
    trip = get_object_or_404(Trip, id=trip_id)

    if request.user == trip.driver:
        messages.error(request, 'Вы не можете забронировать свою же поездку!')
        return redirect('trip_detail', trip_id=trip.id)

    if request.method == 'POST':
        seats = int(request.POST.get('seats', 1))
        notes = request.POST.get('notes', '')

        if seats > trip.available_seats:
            messages.error(request, f'Недостаточно свободных мест. Доступно: {trip.available_seats}')
            return redirect('trip_detail', trip_id=trip.id)

        # Проверяем, не забронировал ли уже пользователь это место
        existing_booking = Booking.objects.filter(trip=trip, passenger=request.user).first()
        if existing_booking:
            messages.error(request, 'Вы уже забронировали место в этой поездке!')
            return redirect('trip_detail', trip_id=trip.id)

        # Создаем бронирование
        booking = Booking.objects.create(
            trip=trip,
            passenger=request.user,
            seats=seats,
            total_price=trip.price * seats,
            notes=notes,
            status='pending'
        )

        # Обновляем количество свободных мест
        trip.available_seats -= seats
        trip.save()

        messages.success(request, f'Бронирование успешно создано! Стоимость: {booking.total_price} сом')
        return redirect('my_trips')

    return redirect('trip_detail', trip_id=trip.id)


@login_required
def my_trips(request):
    """Мои поездки и бронирования"""
    # Поездки пользователя как водителя
    trips_as_driver = Trip.objects.filter(driver=request.user).order_by('-date', '-time')

    # Бронирования пользователя как пассажира
    bookings_as_passenger = Booking.objects.filter(passenger=request.user).order_by('-created_at')

    # Активные поездки (будущие)
    active_trips_as_driver = trips_as_driver.filter(date__gte=timezone.now().date())
    past_trips_as_driver = trips_as_driver.filter(date__lt=timezone.now().date())

    active_bookings = bookings_as_passenger.filter(trip__date__gte=timezone.now().date())
    past_bookings = bookings_as_passenger.filter(trip__date__lt=timezone.now().date())

    context = {
        'active_trips_as_driver': active_trips_as_driver,
        'past_trips_as_driver': past_trips_as_driver,
        'active_bookings': active_bookings,
        'past_bookings': past_bookings,
        'total_trips': trips_as_driver.count(),
        'total_bookings': bookings_as_passenger.count(),
    }
    return render(request, 'trips/my_trips.html', context)


@login_required
def edit_trip(request, trip_id):
    """Редактирование поездки"""
    trip = get_object_or_404(Trip, id=trip_id)

    # Проверяем, что пользователь - владелец поездки
    if request.user != trip.driver:
        messages.error(request, 'Вы не можете редактировать чужую поездку!')
        return redirect('home')

    if request.method == 'POST':
        form = TripForm(request.POST, instance=trip)
        if form.is_valid():
            form.save()
            messages.success(request, 'Поездка успешно обновлена!')
            return redirect('trip_detail', trip_id=trip.id)
    else:
        form = TripForm(instance=trip)

    return render(request, 'trips/edit_trip.html', {'form': form, 'trip': trip})


@login_required
def delete_trip(request, trip_id):
    """Удаление поездки"""
    trip = get_object_or_404(Trip, id=trip_id)

    if request.user != trip.driver:
        messages.error(request, 'Вы не можете удалить чужую поездку!')
        return redirect('home')

    if request.method == 'POST':
        trip_info = f"{trip.origin} → {trip.destination}"
        bookings_count = trip.bookings.count()

        # Удаляем поездку
        trip.delete()

        if bookings_count > 0:
            messages.warning(request, f'Поездка удалена. Отменено {bookings_count} бронирований.')
        else:
            messages.success(request, f'Поездка "{trip_info}" успешно удалена!')

        return redirect('my_trips')

    # GET запрос - показываем страницу подтверждения
    context = {
        'trip': trip,
        'bookings_count': trip.bookings.count()
    }
    return render(request, 'trips/delete_trip.html', context)


@login_required
def cancel_booking(request, booking_id):
    """Отмена бронирования"""
    booking = get_object_or_404(Booking, id=booking_id)

    if request.user != booking.passenger:
        messages.error(request, 'Вы не можете отменить чужое бронирование!')
        return redirect('home')

    if request.method == 'POST':
        trip = booking.trip

        # Возвращаем места
        trip.available_seats += booking.seats
        trip.save()

        # Отменяем бронирование
        booking.status = 'cancelled'
        booking.save()

        messages.success(request, f'Бронирование отменено. {booking.seats} место(а) возвращено в свободный доступ.')
        return redirect('my_trips')

    # GET запрос - показываем страницу подтверждения
    return render(request, 'trips/cancel_booking.html', {'booking': booking})


@login_required
def create_review(request, user_id, trip_id=None):
    """Создание отзыва о пользователе"""
    reviewed_user = get_object_or_404(User, id=user_id)

    if request.user == reviewed_user:
        messages.error(request, 'Вы не можете оставить отзыв самому себе!')
        return redirect('home')

    trip = None
    if trip_id:
        trip = get_object_or_404(Trip, id=trip_id)
        # Проверяем, что пользователь был участником поездки
        is_driver = request.user == trip.driver
        is_passenger = Booking.objects.filter(
            trip=trip,
            passenger=request.user,
            status__in=['confirmed', 'completed']
        ).exists()

        if not (is_driver or is_passenger):
            messages.error(request, 'Вы можете оставить отзыв только участникам поездки!')
            return redirect('trip_detail', trip_id=trip_id)

    # Проверяем, не оставлял ли уже отзыв
    existing_review = Review.objects.filter(
        reviewer=request.user,
        reviewed_user=reviewed_user,
        trip=trip
    ).first()

    if existing_review:
        messages.info(request, 'Вы уже оставили отзыв этому пользователю.')
        if trip:
            return redirect('trip_detail', trip_id=trip.id)
        return redirect('home')

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.reviewer = request.user
            review.reviewed_user = reviewed_user
            if trip:
                review.trip = trip
            review.save()

            messages.success(request, 'Спасибо за ваш отзыв!')

            if trip:
                return redirect('trip_detail', trip_id=trip.id)
            return redirect('home')
    else:
        # Передаем trip в форму как начальное значение
        initial_data = {}
        if trip:
            initial_data['trip'] = trip
        form = ReviewForm(initial=initial_data)

    context = {
        'form': form,
        'reviewed_user': reviewed_user,
        'trip': trip,
    }
    return render(request, 'trips/create_review.html', context)


@login_required
def delete_review(request, review_id):
    """Удаление отзыва"""
    review = get_object_or_404(Review, id=review_id)

    # Проверяем, что пользователь - автор отзыва или администратор
    if request.user != review.reviewer and not request.user.is_staff:
        messages.error(request, 'Вы не можете удалить этот отзыв!')
        return redirect('home')

    if request.method == 'POST':
        reviewed_username = review.reviewed_user.username
        review.delete()
        messages.success(request, 'Отзыв успешно удален!')
        return redirect('home')

    return render(request, 'trips/delete_review.html', {'review': review})


def user_profile(request, username):
    """Профиль пользователя с отзывами"""
    user = get_object_or_404(User, username=username)

    # Получаем отзывы пользователя
    reviews = Review.objects.filter(
        reviewed_user=user,
        is_visible=True
    ).order_by('-created_at')

    # Рассчитываем средний рейтинг
    avg_rating = reviews.aggregate(models.Avg('rating'))['rating__avg'] or 0

    # Статистика пользователя
    trips_as_driver = Trip.objects.filter(driver=user).count()
    bookings_as_passenger = Booking.objects.filter(passenger=user).count()

    context = {
        'profile_user': user,
        'reviews': reviews,
        'avg_rating': round(avg_rating, 1),
        'total_reviews': reviews.count(),
        'trips_as_driver': trips_as_driver,
        'bookings_as_passenger': bookings_as_passenger,
    }
    return render(request, 'trips/user_profile.html', context)


def user_reviews(request, username):
    """Все отзывы пользователя"""
    user = get_object_or_404(User, username=username)
    reviews = Review.objects.filter(reviewed_user=user, is_visible=True).order_by('-created_at')

    # Рассчитываем средний рейтинг
    avg_rating = reviews.aggregate(models.Avg('rating'))['rating__avg'] or 0

    context = {
        'profile_user': user,
        'reviews': reviews,
        'avg_rating': round(avg_rating, 1),
        'total_reviews': reviews.count(),
    }
    return render(request, 'trips/user_reviews.html', context)