from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.authentication.models import User
from apps.factory_plan.models import ProductionPlan


class HRPlan(models.Model):
    """План распределения персонала от HR"""
    STATUS_CHOICES = [
        ('received', 'Получено'),
        ('sent', 'Отправлено'),
    ]
    
    production_plan = models.OneToOneField(ProductionPlan, on_delete=models.CASCADE, related_name='hr_plan', verbose_name=_('План производства'))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='received', verbose_name=_('Статус'))
    
    # Отправитель и получатель
    sender = models.ForeignKey(User, on_delete=models.PROTECT, related_name='sent_hr_plans', verbose_name=_('Отправитель'))
    receiver = models.ForeignKey(User, on_delete=models.PROTECT, related_name='received_hr_plans', null=True, blank=True, verbose_name=_('Получатель'))
    
    # Фиксация даты/времени отправки
    sent_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Дата отправки'))
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('HR План')
        verbose_name_plural = _('HR Планы')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"HR План для {self.production_plan.plan_id}"


class HRArea(models.Model):
    """Участок в HR плане"""
    hr_plan = models.ForeignKey(HRPlan, on_delete=models.CASCADE, related_name='areas', verbose_name=_('HR План'))
    production_area = models.ForeignKey('factory_plan.ProductionArea', on_delete=models.CASCADE, verbose_name=_('Участок производства'))
    personnel_count = models.IntegerField(default=0, verbose_name=_('Количество персонала (из плана)'))
    staff_count = models.IntegerField(default=0, verbose_name=_('Штат'))
    outsourcing_count = models.IntegerField(default=0, verbose_name=_('Аутсорсинг (авто)'))
    
    class Meta:
        verbose_name = _('HR Участок')
        verbose_name_plural = _('HR Участки')
    
    def __str__(self):
        return f"{self.hr_plan} - {self.production_area.name}"


class HROperation(models.Model):
    """Операция в HR плане"""
    hr_area = models.ForeignKey(HRArea, on_delete=models.CASCADE, related_name='operations', verbose_name=_('HR Участок'))
    production_operation = models.ForeignKey('factory_plan.ProductionOperation', on_delete=models.CASCADE, verbose_name=_('Операция производства'))
    personnel_count = models.IntegerField(default=0, verbose_name=_('Количество персонала'))
    staff_count = models.IntegerField(default=0, verbose_name=_('Штат'))
    outsourcing_count = models.IntegerField(default=0, verbose_name=_('Аутсорсинг (авто)'))
    
    class Meta:
        verbose_name = _('HR Операция')
        verbose_name_plural = _('HR Операции')
    
    def __str__(self):
        return f"{self.hr_area} - {self.production_operation.name}"


class HRPlanSummary(models.Model):
    """Итоги HR плана"""
    hr_plan = models.OneToOneField(HRPlan, on_delete=models.CASCADE, related_name='summary', verbose_name=_('HR План'))
    total_personnel = models.IntegerField(default=0, verbose_name=_('Всего персонала'))
    total_staff = models.IntegerField(default=0, verbose_name=_('Всего штата'))
    total_outsourcing = models.IntegerField(default=0, verbose_name=_('Всего аутсорсинга'))
    calculated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Итоги HR плана')
        verbose_name_plural = _('Итоги HR планов')

