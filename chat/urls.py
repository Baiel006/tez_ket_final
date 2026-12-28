from django.urls import path
from . import views

urlpatterns = [
    path('', views.chat_home, name='chat_home'),
    path('with/<int:user_id>/', views.chat_with_user, name='chat_with_user'),
    path('send/<int:user_id>/', views.send_direct_message, name='send_message'),
    path('trip/<int:trip_id>/send/', views.send_message_about_trip, name='send_trip_message'),
    path('unread-count/', views.get_unread_count, name='chat_unread_count'),
path('with/<int:user_id>/trip/<int:trip_id>/', views.chat_with_user, name='chat_with_user_with_trip'),
]