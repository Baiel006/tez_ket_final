from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator


class Trip(models.Model):
    driver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='trips_as_driver',
        verbose_name='Водитель'
    )
    origin = models.CharField(max_length=255, verbose_name='Откуда')
    destination = models.CharField(max_length=255, verbose_name='Куда')
    date = models.DateField(verbose_name='Дата поездки')
    time = models.TimeField(verbose_name='Время отправления')
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name='Цена (сом)'
    )
    available_seats = models.PositiveIntegerField(
        verbose_name='Количество свободных мест'
    )
    car_model = models.CharField(max_length=100, blank=True, verbose_name='Модель машины')
    car_color = models.CharField(max_length=50, blank=True, verbose_name='Цвет машины')
    car_number = models.CharField(max_length=20, blank=True, verbose_name='Номер машины')
    description = models.TextField(blank=True, verbose_name='Дополнительная информация')

    # Координаты для карты (опционально)
    origin_lat = models.FloatField(null=True, blank=True, verbose_name='Широта отправления')
    origin_lng = models.FloatField(null=True, blank=True, verbose_name='Долгота отправления')
    destination_lat = models.FloatField(null=True, blank=True, verbose_name='Широта назначения')
    destination_lng = models.FloatField(null=True, blank=True, verbose_name='Долгота назначения')

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')

    class Meta:
        ordering = ['date', 'time']
        verbose_name = 'Поездка'
        verbose_name_plural = 'Поездки'

    def __str__(self):
        return f"{self.origin} → {self.destination} ({self.date})"


class Booking(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Ожидание'),
        ('confirmed', 'Подтверждено'),
        ('cancelled', 'Отменено'),
        ('completed', 'Завершено'),
    )

    trip = models.ForeignKey(
        Trip,
        on_delete=models.CASCADE,
        related_name='bookings',
        verbose_name='Поездка'
    )
    passenger = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings_as_passenger',
        verbose_name='Пассажир'
    )
    seats = models.PositiveIntegerField(default=1, verbose_name='Количество мест')
    total_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Общая стоимость'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='Статус'
    )
    notes = models.TextField(blank=True, verbose_name='Примечания')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата бронирования')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Бронирование'
        verbose_name_plural = 'Бронирования'

    def __str__(self):
        return f"{self.passenger} → {self.trip}"

    def save(self, *args, **kwargs):
        # Автоматически рассчитываем общую стоимость
        if not self.total_price:
            self.total_price = self.trip.price * self.seats
        super().save(*args, **kwargs)


class Review(models.Model):
    RATING_CHOICES = (
        (1, '1 - Очень плохо'),
        (2, '2 - Плохо'),
        (3, '3 - Удовлетворительно'),
        (4, '4 - Хорошо'),
        (5, '5 - Отлично'),
    )

    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='given_reviews',
        verbose_name='Автор отзыва'
    )
    reviewed_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Пользователь'
    )
    trip = models.ForeignKey(
        Trip,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='reviews',
        verbose_name='Поездка'
    )
    rating = models.PositiveSmallIntegerField(
        choices=RATING_CHOICES,
        default=5,
        verbose_name='Оценка'
    )
    comment = models.TextField(verbose_name='Комментарий')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    is_visible = models.BooleanField(default=True, verbose_name='Видимый')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        unique_together = ['reviewer', 'reviewed_user', 'trip']

    def __str__(self):
        return f"{self.reviewer} → {self.reviewed_user}: {self.rating}/5"

    def get_stars(self):
        """Возвращает HTML для отображения звезд"""
        full_stars = self.rating
        empty_stars = 5 - self.rating

        stars_html = ''
        for i in range(full_stars):
            stars_html += '<i class="bi bi-star-fill text-warning"></i>'
        for i in range(empty_stars):
            stars_html += '<i class="bi bi-star text-warning"></i>'

        return stars_html