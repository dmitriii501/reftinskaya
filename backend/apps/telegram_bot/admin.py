from django.contrib import admin
from .models import TelegramSession


@admin.register(TelegramSession)
class TelegramSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'chat_id', 'username', 'phone_number', 'is_verified', 'last_activity']
    list_filter = ['is_verified', 'last_activity']
    search_fields = ['user__username', 'username', 'phone_number', 'chat_id']

