# Этот файл будет использоваться для обработки сигналов Django
# Например, создание профиля при регистрации пользователя

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from .models import CustomUser

# Пример сигнала: выполнить что-то после сохранения пользователя
# @receiver(post_save, sender=CustomUser)
# def create_user_profile(sender, instance, created, **kwargs):
#     if created:
#         print(f"Создан новый пользователь: {instance.username}")