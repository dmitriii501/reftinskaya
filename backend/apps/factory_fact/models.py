from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from apps.authentication.models import User
from apps.outsourcing_plan.models import OutsourcingPlan, OutsourcingOperation


class WorkFact(models.Model):
    """Фактическая работа персонала (фиксация Мастером от Фабрики)"""
    outsourcing_operation = models.ForeignKey(OutsourcingOperation, on_delete=models.PROTECT, related_name='work_facts', verbose_name=_('Операция'))
    work_date = models.DateField(verbose_name=_('Дата работы'))
    
    # Время работы
    start_time = models.TimeField(null=True, blank=True, verbose_name=_('Время начала'))
    end_time = models.TimeField(null=True, blank=True, verbose_name=_('Время окончания'))
    
    # Перестановка на другую операцию
    moved_to_operation = models.ForeignKey(OutsourcingOperation, on_delete=models.SET_NULL, null=True, blank=True, related_name='moved_work_facts', verbose_name=_('Перемещен на операцию'))
    
    # Штрафы
    penalty_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name=_('Сумма штрафа'))
    penalty_reason = models.TextField(blank=True, verbose_name=_('Причина штрафа'))
    
    # Фиксация создателя
    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='created_work_facts', verbose_name=_('Создано'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Факт работы')
        verbose_name_plural = _('Факты работы')
        ordering = ['-work_date', '-created_at']
        unique_together = [['outsourcing_operation', 'work_date']]
        indexes = [
            models.Index(fields=['work_date', 'outsourcing_operation']),
        ]
    
    def __str__(self):
        return f"{self.outsourcing_operation.employee} - {self.work_date}"


class Explanation(models.Model):
    """Пояснения к фактам работы"""
    work_fact = models.ForeignKey(WorkFact, on_delete=models.CASCADE, related_name='explanations', verbose_name=_('Факт работы'))
    explanation_id = models.CharField(max_length=50, unique=True, verbose_name=_('ID пояснения'))
    text = models.TextField(verbose_name=_('Текст пояснения'))
    
    # Фиксация создателя
    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='created_explanations', verbose_name=_('Создано'))
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Пояснение')
        verbose_name_plural = _('Пояснения')
        ordering = ['created_at']  # Старые → новые
    
    def __str__(self):
        return f"Пояснение {self.explanation_id} для {self.work_fact}"

