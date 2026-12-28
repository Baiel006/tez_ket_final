from django.contrib import admin
from .models import Trip, Booking

class BookingInline(admin.TabularInline):
    model = Booking
    extra = 0
    readonly_fields = ('created_at',)

@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ('origin', 'destination', 'date', 'time', 'price', 'available_seats', 'driver', 'created_at')
    list_filter = ('date', 'driver__user_type', 'created_at')
    search_fields = ('origin', 'destination', 'driver__username', 'car_number')
    inlines = [BookingInline]
    fieldsets = (
        ('Основная информация', {
            'fields': ('driver', 'origin', 'destination', 'date', 'time')
        }),
        ('Цена и места', {
            'fields': ('price', 'available_seats')
        }),
        ('Информация о машине', {
            'fields': ('car_model', 'car_color', 'car_number'),
            'classes': ('collapse',)
        }),
        ('Дополнительно', {
            'fields': ('description',),
            'classes': ('collapse',)
        }),
    )

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('trip', 'passenger', 'seats', 'total_price', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('passenger__username', 'trip__origin', 'trip__destination')
    list_editable = ('status',)