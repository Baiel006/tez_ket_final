# 📁 users/decorators.py
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.http import HttpResponseForbidden
import logging

logger = logging.getLogger('security')


def role_required(allowed_roles):
    """
    Декоратор для проверки роли пользователя (УД-01, УД-02)

    Примеры:
        @role_required(['driver'])
        @role_required(['driver', 'admin'])
    """

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Необходимо войти в систему')
                return redirect('login')

            user_role = getattr(request.user, 'user_type', '')

            if user_role not in allowed_roles and not request.user.is_staff:
                logger.warning(
                    f"Access denied: {request.user.username} (role: {user_role}) tried to access {request.path}")
                return HttpResponseForbidden("У вас нет прав для доступа к этой странице")

            return view_func(request, *args, **kwargs)

        return _wrapped_view

    return decorator


def driver_required(view_func):
    """Декоратор для водителей"""
    return role_required(['driver'])(view_func)


def passenger_required(view_func):
    """Декоратор для пассажиров"""
    return role_required(['passenger'])(view_func)