from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import ValidationError
from django.utils import timezone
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
    
    def can_be_edited(self):
        """Проверка возможности редактирования"""
        return self.status in ['received', 'rejected']
    
    def send_for_approval(self):
        """Отправка на согласование"""
        self.status = 'pending_approval'
        self.sent_at = timezone.now()
        self.save()
    
    def approve(self):
        """Утверждение плана"""
        self.status = 'approved'
        self.save()
    
    def reject(self):
        """Отклонение плана"""
        self.status = 'rejected'
        self.save()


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
    
    def clean(self):
        """Валидация данных"""
        if self.start_date and self.end_date:
            if self.end_date < self.start_date:
                raise ValidationError({'end_date': 'Дата окончания не может быть раньше даты начала'})
        
        # Проверка пересечений дат для сотрудника
        if self.employee and self.start_date and self.end_date:
            overlapping = OutsourcingOperation.objects.filter(
                employee=self.employee,
                start_date__lte=self.end_date,
                end_date__gte=self.start_date
            ).exclude(pk=self.pk if self.pk else None)
            
            if overlapping.exists():
                raise ValidationError('У сотрудника уже есть назначение на пересекающийся период')
    
    def save(self, *args, **kwargs):
        # Валидация перед сохранением
        self.full_clean()
        
        super().save(*args, **kwargs)
        
        # Обновление статуса сотрудника
        if self.employee:
            self.employee.update_status()

