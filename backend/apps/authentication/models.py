from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class Role(models.Model):
    """Роли пользователей системы"""
    ROLE_CHOICES = [
        ('production_director', 'Директор по производству'),
        ('factory_hr', 'HR-специалист от Фабрики'),
        ('outsourcing_director', 'Директор по аутсорсингу'),
        ('outsourcing_manager', 'Менеджер от Аутсорсера'),
        ('outsourcing_hr', 'HR-специалист от Аутсорсера'),
        ('temp_employee', 'Временный сотрудник'),
        ('commandant', 'Комендант'),
        ('factory_master', 'Мастер от Фабрики'),
        ('outsourcing_master', 'Мастер от Аутсорсера'),
    ]
    
    name = models.CharField(max_length=50, choices=ROLE_CHOICES, unique=True, verbose_name=_('Название роли'))
    description = models.TextField(blank=True, verbose_name=_('Описание'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Роль')
        verbose_name_plural = _('Роли')
        ordering = ['name']
    
    def __str__(self):
        return self.get_name_display()


class User(AbstractUser):
    """Расширенная модель пользователя"""
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name=_('Телефон'))
    telegram_id = models.BigIntegerField(blank=True, null=True, unique=True, verbose_name=_('Telegram ID'))
    telegram_username = models.CharField(max_length=100, blank=True, null=True, verbose_name=_('Telegram username'))
    role = models.ForeignKey(Role, on_delete=models.PROTECT, related_name='users', null=True, blank=True, verbose_name=_('Роль'))
    is_active = models.BooleanField(default=True, verbose_name=_('Активен'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Пользователь')
        verbose_name_plural = _('Пользователи')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.username} ({self.get_full_name() or self.email})"


class Permission(models.Model):
    """Права доступа"""
    name = models.CharField(max_length=100, unique=True, verbose_name=_('Название права'))
    codename = models.CharField(max_length=100, unique=True, verbose_name=_('Кодовое имя'))
    description = models.TextField(blank=True, verbose_name=_('Описание'))
    roles = models.ManyToManyField(Role, related_name='permissions', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Право доступа')
        verbose_name_plural = _('Права доступа')
        ordering = ['name']
    
    def __str__(self):
        return self.name

