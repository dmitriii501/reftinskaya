from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.authentication.models import User
from apps.factory_fact.models import WorkFact, Explanation


class OutsourcingWorkFact(models.Model):
    """Фактическая работа персонала (фиксация Мастером от Аутсорсера)"""
    work_fact = models.ForeignKey(WorkFact, on_delete=models.CASCADE, related_name='outsourcing_facts', verbose_name=_('Факт работы'))
    
    # Комментарии (без времени начала/окончания)
    comment = models.TextField(blank=True, verbose_name=_('Комментарий'))
    
    # Штрафы
    penalty_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name=_('Сумма штрафа'))
    penalty_reason = models.TextField(blank=True, verbose_name=_('Причина штрафа'))
    
    # Фиксация создателя
    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='created_outsourcing_work_facts', verbose_name=_('Создано'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Факт работы (Аутсорсинг)')
        verbose_name_plural = _('Факты работы (Аутсорсинг)')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Аутсорсинг факт для {self.work_fact}"


class OutsourcingExplanation(models.Model):
    """Пояснения от Мастера Аутсорсера"""
    explanation = models.ForeignKey(Explanation, on_delete=models.CASCADE, related_name='outsourcing_explanations', verbose_name=_('Пояснение'))
    explanation_id = models.CharField(max_length=50, unique=True, verbose_name=_('ID пояснения'))
    text = models.TextField(verbose_name=_('Текст пояснения'))
    
    # Фиксация создателя
    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='created_outsourcing_explanations', verbose_name=_('Создано'))
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Пояснение (Аутсорсинг)')
        verbose_name_plural = _('Пояснения (Аутсорсинг)')
        ordering = ['created_at']
    
    def __str__(self):
        return f"Пояснение {self.explanation_id} от Аутсорсера"

