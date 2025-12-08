from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.authentication.models import User


class TelegramSession(models.Model):
    """Сессии пользователей Telegram"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='telegram_session', verbose_name=_('Пользователь'))
    chat_id = models.BigIntegerField(unique=True, verbose_name=_('Chat ID'))
    username = models.CharField(max_length=100, blank=True, null=True, verbose_name=_('Username'))
    first_name = models.CharField(max_length=100, blank=True, null=True, verbose_name=_('Имя'))
    last_name = models.CharField(max_length=100, blank=True, null=True, verbose_name=_('Фамилия'))
    
    # Авторизация
    phone_number = models.CharField(max_length=20, blank=True, null=True, verbose_name=_('Номер телефона'))
    is_verified = models.BooleanField(default=False, verbose_name=_('Верифицирован'))
    
    # Состояние бота
    current_state = models.CharField(max_length=100, blank=True, verbose_name=_('Текущее состояние'))
    state_data = models.JSONField(default=dict, blank=True, verbose_name=_('Данные состояния'))
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_activity = models.DateTimeField(auto_now=True, verbose_name=_('Последняя активность'))
    
    class Meta:
        verbose_name = _('Telegram сессия')
        verbose_name_plural = _('Telegram сессии')
        ordering = ['-last_activity']
    
    def __str__(self):
        return f"Telegram: {self.user.username} ({self.chat_id})"

