from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.db.models import Q
from datetime import date, timedelta
from apps.authentication.models import User
from apps.core.utils import generate_employee_id


def calculate_age(birth_date):
    """Вычисление возраста по дате рождения"""
    if not birth_date:
        return None
    today = date.today()
    return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))


class EmployeeManager(models.Manager):
    """Менеджер для сложных запросов сотрудников"""
    
    def active(self):
        """Активные (не архивированные) сотрудники"""
        return self.filter(is_archived=False)
    
    def needing_accommodation(self):
        """Сотрудники, нуждающиеся в жилье"""
        return self.filter(needs_accommodation=True, is_archived=False)
    
    def available_for_assignment(self, start_date, end_date):
        """Сотрудники, доступные для назначения на период"""
        from apps.outsourcing_plan.models import OutsourcingOperation
        
        # Сотрудники, которые уже назначены на пересекающиеся периоды
        assigned_employee_ids = OutsourcingOperation.objects.filter(
            start_date__lte=end_date,
            end_date__gte=start_date
        ).values_list('employee_id', flat=True)
        
        return self.active().exclude(id__in=assigned_employee_ids)
    
    def in_reserve(self):
        """Сотрудники в резерве"""
        return self.active().filter(status='in_reserve')
    
    def in_plan(self):
        """Сотрудники в плане"""
        return self.active().filter(status='in_plan')
    
    def working(self):
        """Работающие сотрудники"""
        return self.active().filter(status='working')


class Employee(models.Model):
    """Профиль временного сотрудника"""
    STATUS_CHOICES = [
        ('in_reserve', 'В резерве'),
        ('in_plan', 'В плане'),
        ('working', 'Работает'),
    ]
    
    CITIZENSHIP_CHOICES = [
        ('RF', 'Российская Федерация'),
        ('OTHER', 'Другое'),
    ]
    
    employee_id = models.CharField(max_length=50, unique=True, verbose_name=_('ID сотрудника'))
    
    # Основная информация
    first_name = models.CharField(max_length=100, verbose_name=_('Имя'))
    last_name = models.CharField(max_length=100, verbose_name=_('Фамилия'))
    middle_name = models.CharField(max_length=100, blank=True, verbose_name=_('Отчество'))
    birth_date = models.DateField(verbose_name=_('Дата рождения'))
    age = models.IntegerField(null=True, blank=True, verbose_name=_('Возраст'))
    citizenship = models.CharField(max_length=10, choices=CITIZENSHIP_CHOICES, default='RF', verbose_name=_('Гражданство'))
    
    # Контакты
    phone = models.CharField(max_length=20, verbose_name=_('Телефон'))
    email = models.EmailField(blank=True, null=True, verbose_name=_('Email'))
    
    # Проживание
    needs_accommodation = models.BooleanField(default=False, verbose_name=_('Нуждается в жилье'))
    accommodation_address = models.CharField(max_length=500, blank=True, verbose_name=_('Адрес проживания'))
    
    # Статус
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_reserve', verbose_name=_('Статус'))
    is_archived = models.BooleanField(default=False, verbose_name=_('Архивирован'))
    
    # Связь с пользователем системы (если есть)
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='employee_profile', verbose_name=_('Пользователь'))
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    objects = EmployeeManager()
    
    class Meta:
        verbose_name = _('Сотрудник')
        verbose_name_plural = _('Сотрудники')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'is_archived']),
            models.Index(fields=['employee_id']),
            models.Index(fields=['needs_accommodation', 'is_archived']),
        ]
    
    def __str__(self):
        return f"{self.last_name} {self.first_name} ({self.employee_id})"
    
    def save(self, *args, **kwargs):
        # Автогенерация уникального ID при создании
        if not self.employee_id:
            self.employee_id = generate_employee_id()
            # Проверка на уникальность
            while Employee.objects.filter(employee_id=self.employee_id).exists():
                self.employee_id = generate_employee_id()
        
        # Автоматический расчет возраста
        if self.birth_date:
            self.age = calculate_age(self.birth_date)
        
        # Автоподстановка адреса в "Нуждается в жилье"
        if self.accommodation_address and not self.needs_accommodation:
            self.needs_accommodation = True
        
        # Страна по умолчанию для РФ
        if self.citizenship == 'RF' and not hasattr(self, '_country_set'):
            # Зарезервировано под установку страны по умолчанию; без страны просто пропускаем
            pass
        
        super().save(*args, **kwargs)
    
    def get_full_name(self):
        """Полное ФИО сотрудника"""
        parts = [self.last_name, self.first_name]
        if self.middle_name:
            parts.append(self.middle_name)
        return ' '.join(parts)
    
    def update_status(self):
        """Автоматическое обновление статуса сотрудника"""
        from apps.outsourcing_plan.models import OutsourcingOperation
        today = date.today()
        
        # Проверка текущих назначений
        current_assignments = OutsourcingOperation.objects.filter(
            employee=self,
            start_date__lte=today,
            end_date__gte=today
        )
        
        # Проверка будущих назначений
        future_assignments = OutsourcingOperation.objects.filter(
            employee=self,
            start_date__gt=today
        )
        
        if current_assignments.exists():
            self.status = 'working'
        elif future_assignments.exists():
            self.status = 'in_plan'
        else:
            self.status = 'in_reserve'
        
        self.save(update_fields=['status'])


class EmployeeDocument(models.Model):
    """Документы сотрудника"""
    DOCUMENT_TYPES = [
        ('passport', 'Паспорт'),
        ('work_permit', 'Разрешение на работу'),
        ('migration_card', 'Миграционная карта'),
        ('other', 'Другое'),
    ]
    
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='documents', verbose_name=_('Сотрудник'))
    document_type = models.CharField(max_length=50, choices=DOCUMENT_TYPES, verbose_name=_('Тип документа'))
    document_number = models.CharField(max_length=100, verbose_name=_('Номер документа'))
    issue_date = models.DateField(verbose_name=_('Дата выдачи'))
    expiry_date = models.DateField(null=True, blank=True, verbose_name=_('Дата окончания действия'))
    file = models.FileField(upload_to='documents/', blank=True, null=True, verbose_name=_('Файл'))
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Документ сотрудника')
        verbose_name_plural = _('Документы сотрудников')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.employee} - {self.get_document_type_display()}"

