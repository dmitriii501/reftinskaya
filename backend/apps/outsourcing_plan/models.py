from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.authentication.models import User
from apps.hr_plan.models import HRPlan


class OutsourcingPlan(models.Model):
    """План распределения персонала от Аутсорсера"""
    STATUS_CHOICES = [
        ('received', 'Получено'),
        ('pending_approval', 'На согласовании'),
        ('approved', 'Утверждено'),
        ('rejected', 'Не утверждено'),
    ]
    
    hr_plan = models.OneToOneField(HRPlan, on_delete=models.CASCADE, related_name='outsourcing_plan', verbose_name=_('HR План'))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='received', verbose_name=_('Статус'))
    
    # Отправитель и получатель
    sender = models.ForeignKey(User, on_delete=models.PROTECT, related_name='sent_outsourcing_plans', verbose_name=_('Отправитель'))
    receiver = models.ForeignKey(User, on_delete=models.PROTECT, related_name='received_outsourcing_plans', null=True, blank=True, verbose_name=_('Получатель'))
    
    # Фиксация даты/времени отправки
    sent_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Дата отправки'))
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('План аутсорсинга')
        verbose_name_plural = _('Планы аутсорсинга')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"План аутсорсинга для {self.hr_plan.production_plan.plan_id}"


class OutsourcingOperation(models.Model):
    """Операция в плане аутсорсинга с назначенными сотрудниками"""
    outsourcing_plan = models.ForeignKey(OutsourcingPlan, on_delete=models.CASCADE, related_name='operations', verbose_name=_('План аутсорсинга'))
    hr_operation = models.ForeignKey('hr_plan.HROperation', on_delete=models.CASCADE, verbose_name=_('HR Операция'))
    employee = models.ForeignKey('employees.Employee', on_delete=models.PROTECT, related_name='assigned_operations', verbose_name=_('Сотрудник'))
    start_date = models.DateField(verbose_name=_('Дата начала'))
    end_date = models.DateField(verbose_name=_('Дата окончания'))
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Операция аутсорсинга')
        verbose_name_plural = _('Операции аутсорсинга')
        unique_together = [['employee', 'start_date', 'end_date']]  # Один сотрудник - одна операция в период
    
    def __str__(self):
        return f"{self.employee} - {self.hr_operation} ({self.start_date} - {self.end_date})"

