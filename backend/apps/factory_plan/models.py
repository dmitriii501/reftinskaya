from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.authentication.models import User


class ProductionPlan(models.Model):
    """План потребности в персонале от Фабрики"""
    STATUS_CHOICES = [
        ('in_progress', 'В доработке'),
        ('sent', 'Отправлено'),
        ('completed', 'Завершен'),
    ]
    
    plan_id = models.CharField(max_length=50, unique=True, verbose_name=_('ID плана'))
    start_date = models.DateField(verbose_name=_('Дата начала'))
    end_date = models.DateField(verbose_name=_('Дата окончания'))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_progress', verbose_name=_('Статус'))
    
    # Отправитель и получатель
    sender = models.ForeignKey(User, on_delete=models.PROTECT, related_name='sent_production_plans', verbose_name=_('Отправитель'))
    receiver = models.ForeignKey(User, on_delete=models.PROTECT, related_name='received_production_plans', null=True, blank=True, verbose_name=_('Получатель'))
    
    # Фиксация даты/времени отправки
    sent_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Дата отправки'))
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('План производства')
        verbose_name_plural = _('Планы производства')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"План {self.plan_id} ({self.start_date} - {self.end_date})"


class ProductionArea(models.Model):
    """Участок производства"""
    plan = models.ForeignKey(ProductionPlan, on_delete=models.CASCADE, related_name='areas', verbose_name=_('План'))
    name = models.CharField(max_length=200, verbose_name=_('Название участка'))
    order = models.IntegerField(default=0, verbose_name=_('Порядок'))
    
    class Meta:
        verbose_name = _('Участок')
        verbose_name_plural = _('Участки')
        ordering = ['order', 'name']
    
    def __str__(self):
        return f"{self.plan.plan_id} - {self.name}"


class ProductionOperation(models.Model):
    """Операция на участке"""
    area = models.ForeignKey(ProductionArea, on_delete=models.CASCADE, related_name='operations', verbose_name=_('Участок'))
    name = models.CharField(max_length=200, verbose_name=_('Название операции'))
    personnel_count = models.IntegerField(default=0, verbose_name=_('Количество персонала'))
    order = models.IntegerField(default=0, verbose_name=_('Порядок'))
    
    class Meta:
        verbose_name = _('Операция')
        verbose_name_plural = _('Операции')
        ordering = ['order', 'name']
    
    def __str__(self):
        return f"{self.area.name} - {self.name}"


class ProductionPlanSummary(models.Model):
    """Итоги плана (автоматический расчет)"""
    plan = models.OneToOneField(ProductionPlan, on_delete=models.CASCADE, related_name='summary', verbose_name=_('План'))
    total_personnel = models.IntegerField(default=0, verbose_name=_('Всего персонала'))
    total_areas = models.IntegerField(default=0, verbose_name=_('Всего участков'))
    total_operations = models.IntegerField(default=0, verbose_name=_('Всего операций'))
    calculated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Итоги плана')
        verbose_name_plural = _('Итоги планов')

