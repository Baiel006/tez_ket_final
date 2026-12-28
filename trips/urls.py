from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('trips/create/', views.create_trip, name='create_trip'),
    path('trips/search/', views.search_trips, name='search_trips'),
    path('trips/<int:trip_id>/', views.trip_detail, name='trip_detail'),
    path('trips/<int:trip_id>/book/', views.book_trip, name='book_trip'),
    path('my-trips/', views.my_trips, name='my_trips'),
    path('trips/<int:trip_id>/edit/', views.edit_trip, name='edit_trip'),
    path('trips/<int:trip_id>/delete/', views.delete_trip, name='delete_trip'),
    path('bookings/<int:booking_id>/cancel/', views.cancel_booking, name='cancel_booking'),
    # Отзывы
    path('reviews/<int:user_id>/create/', views.create_review, name='create_review'),
    path('reviews/<int:user_id>/trip/<int:trip_id>/create/', views.create_review, name='create_trip_review'),
    path('reviews/<int:review_id>/delete/', views.delete_review, name='delete_review'),
    path('users/<str:username>/reviews/', views.user_reviews, name='user_reviews'),
    # Профиль пользователя
# Измените с 'profile/' на что-то другое, например:
path('user-profile/<str:username>/', views.user_profile, name='user_profile'),
]