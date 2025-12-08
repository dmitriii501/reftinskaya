from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.authentication.models import User


class Notification(models.Model):
    """Уведомления для пользователей"""
    NOTIFICATION_TYPES = [
        ('new_plan', 'Новый план'),
        ('plan_status_changed', 'Изменение статуса плана'),
        ('explanation', 'Новое пояснение'),
        ('document_expiry', 'Срок действия документа'),
        ('task_reminder', 'Напоминание о задаче'),
        ('other', 'Другое'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications', verbose_name=_('Пользователь'))
    notification_type = models.CharField(max_length=50, choices=NOTIFICATION_TYPES, verbose_name=_('Тип уведомления'))
    title = models.CharField(max_length=200, verbose_name=_('Заголовок'))
    message = models.TextField(verbose_name=_('Сообщение'))
    
    # Ссылка на связанный объект (план, пояснение и т.д.)
    related_object_type = models.CharField(max_length=50, blank=True, verbose_name=_('Тип объекта'))
    related_object_id = models.IntegerField(null=True, blank=True, verbose_name=_('ID объекта'))
    
    is_read = models.BooleanField(default=False, verbose_name=_('Прочитано'))
    read_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Дата прочтения'))
    
    # Push уведомление в Telegram
    telegram_sent = models.BooleanField(default=False, verbose_name=_('Отправлено в Telegram'))
    telegram_sent_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Дата отправки в Telegram'))
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Уведомление')
        verbose_name_plural = _('Уведомления')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.user} - {self.title}"

