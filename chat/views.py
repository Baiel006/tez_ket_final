from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.http import JsonResponse
from django.utils import timezone
from .models import ChatMessage
from trips.models import Trip, Booking
from users.models import CustomUser
from .forms import ChatMessageForm, DirectMessageForm
import json


@login_required
def chat_home(request):
    """Главная страница чата со списком диалогов"""
    user = request.user

    # Получаем всех пользователей, с которыми есть переписка
    conversations = ChatMessage.objects.filter(
        Q(sender=user) | Q(recipient=user)
    ).values('sender', 'recipient').distinct()

    # Собираем уникальных собеседников
    user_ids = set()
    for conv in conversations:
        if conv['sender'] != user.id:
            user_ids.add(conv['sender'])
        if conv['recipient'] != user.id:
            user_ids.add(conv['recipient'])

    # Получаем информацию о собеседниках
    interlocutors = CustomUser.objects.filter(id__in=user_ids).annotate(
        unread_count=Count('received_messages',
                           filter=Q(received_messages__is_read=False, received_messages__sender=user))
    )

    # Получаем последнее сообщение для каждого диалога
    for interlocutor in interlocutors:
        last_message = ChatMessage.objects.filter(
            Q(sender=user, recipient=interlocutor) | Q(sender=interlocutor, recipient=user)
        ).order_by('-created_at').first()
        interlocutor.last_message = last_message
        interlocutor.unread = ChatMessage.objects.filter(
            sender=interlocutor, recipient=user, is_read=False
        ).count()

    context = {
        'interlocutors': interlocutors,
        'active_chats': interlocutors.count(),
        'total_unread': ChatMessage.objects.filter(recipient=user, is_read=False).count(),
    }
    return render(request, 'chat/chat_home.html', context)


@login_required
def chat_with_user(request, user_id, trip_id=None):
    """Чат с конкретным пользователем"""
    recipient = get_object_or_404(CustomUser, id=user_id)
    user = request.user

    if user == recipient:
        messages.error(request, 'Вы не можете писать самому себе!')
        return redirect('chat_home')

    trip = None
    if trip_id:
        trip = get_object_or_404(Trip, id=trip_id)
        # Проверяем, связан ли пользователь с поездкой
        if user != trip.driver and not Booking.objects.filter(trip=trip, passenger=user).exists():
            messages.error(request, 'Вы не можете писать о этой поездке!')
            return redirect('trip_detail', trip_id=trip_id)

    # Получаем историю сообщений
    chat_messages = ChatMessage.objects.filter(
        Q(sender=user, recipient=recipient) | Q(sender=recipient, recipient=user)
    ).order_by('created_at')[:100]

    # Помечаем сообщения как прочитанные
    unread_messages = ChatMessage.objects.filter(
        sender=recipient, recipient=user, is_read=False
    )
    for msg in unread_messages:
        msg.mark_as_read()

    if request.method == 'POST':
        form = ChatMessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.sender = user
            message.recipient = recipient
            if trip:
                message.trip = trip
            message.save()

            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'message': message.message,
                    'created_at': message.created_at.strftime('%H:%M'),
                    'message_id': message.id
                })

            messages.success(request, 'Сообщение отправлено!')
            return redirect('chat_with_user', user_id=user_id, trip_id=trip_id)
    else:
        form = ChatMessageForm(initial={'recipient': recipient.id, 'trip': trip.id if trip else None})

    context = {
        'recipient': recipient,
        'trip': trip,
        'chat_messages': chat_messages,
        'form': form,
        'unread_count': ChatMessage.objects.filter(recipient=user, is_read=False).count(),
    }

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'messages': list(chat_messages.values('id', 'message', 'sender_id', 'created_at')),
            'user_id': user.id
        })

    return render(request, 'chat/chat_detail.html', context)


@login_required
def send_direct_message(request, user_id):
    """Отправка прямого сообщения"""
    recipient = get_object_or_404(CustomUser, id=user_id)
    user = request.user

    if user == recipient:
        messages.error(request, 'Вы не можете писать самому себе!')
        return redirect('user_list')

    if request.method == 'POST':
        form = DirectMessageForm(request.POST)
        if form.is_valid():
            message_text = form.cleaned_data['message']

            # Создаем сообщение
            ChatMessage.objects.create(
                sender=user,
                recipient=recipient,
                message=message_text
            )

            messages.success(request, f'Сообщение отправлено пользователю {recipient.username}!')
            return redirect('chat_with_user', user_id=user_id)
    else:
        form = DirectMessageForm(initial={'recipient': user_id})

    context = {
        'recipient': recipient,
        'form': form,
    }
    return render(request, 'chat/send_message.html', context)


@login_required
def send_message_about_trip(request, trip_id):
    """Отправка сообщения о конкретной поездке"""
    trip = get_object_or_404(Trip, id=trip_id)
    user = request.user

    if user == trip.driver:
        messages.error(request, 'Вы не можете писать себе о своей поездке!')
        return redirect('trip_detail', trip_id=trip_id)

    # Проверяем, есть ли уже бронирование
    existing_booking = Booking.objects.filter(trip=trip, passenger=user).first()

    if request.method == 'POST':
        form = DirectMessageForm(request.POST)
        if form.is_valid():
            message_text = form.cleaned_data['message']

            # Создаем сообщение с привязкой к поездке
            ChatMessage.objects.create(
                sender=user,
                recipient=trip.driver,
                trip=trip,
                message=f"[Поездка: {trip.origin} → {trip.destination}]\n{message_text}"
            )

            messages.success(request, f'Сообщение отправлено водителю {trip.driver.username}!')
            # В функции send_message_about_trip на строке:
            return redirect('chat_with_user', user_id=trip.driver.id)
    else:
        form = DirectMessageForm(initial={'recipient': trip.driver.id})

    context = {
        'trip': trip,
        'form': form,
        'existing_booking': existing_booking,
    }
    return render(request, 'chat/send_trip_message.html', context)


@login_required
def get_unread_count(request):
    """Получить количество непрочитанных сообщений (для AJAX)"""
    unread_count = ChatMessage.objects.filter(recipient=request.user, is_read=False).count()
    return JsonResponse({'unread_count': unread_count})


@login_required
def mark_as_read(request, message_id):
    """Пометить сообщение как прочитанное"""
    message = get_object_or_404(ChatMessage, id=message_id, recipient=request.user)
    message.mark_as_read()
    return JsonResponse({'success': True})


@login_required
def delete_conversation(request, user_id):
    """Удалить всю переписку с пользователем"""
    recipient = get_object_or_404(CustomUser, id=user_id)

    if request.method == 'POST':
        # Удаляем все сообщения в обе стороны
        ChatMessage.objects.filter(
            Q(sender=request.user, recipient=recipient) |
            Q(sender=recipient, recipient=request.user)
        ).delete()

        messages.success(request, f'Переписка с {recipient.username} удалена!')
        return redirect('chat_home')

    return render(request, 'chat/delete_conversation.html', {'recipient': recipient})