from django.contrib import admin
from .models import ChatMessage


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'recipient', 'trip', 'message_preview', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at', 'trip')
    search_fields = ('sender__username', 'recipient__username', 'message')
    readonly_fields = ('created_at',)

    def message_preview(self, obj):
        return obj.message[:50] + '...' if len(obj.message) > 50 else obj.message

    message_preview.short_description = 'Сообщение'