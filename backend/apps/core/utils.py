"""
Утилиты для генерации уникальных ID
"""
import uuid
from datetime import datetime
from django.utils import timezone


def generate_unique_id(prefix='', length=8):
    """
    Генерация уникального ID с префиксом
    
    Args:
        prefix: Префикс для ID (например, 'PLAN', 'BOOK', 'EXP')
        length: Длина случайной части
    
    Returns:
        str: Уникальный ID в формате PREFIX-YYYYMMDD-XXXXXX
    """
    date_part = datetime.now().strftime('%Y%m%d')
    random_part = uuid.uuid4().hex[:length].upper()
    
    if prefix:
        return f"{prefix}-{date_part}-{random_part}"
    return f"{date_part}-{random_part}"


def generate_plan_id():
    """Генерация ID для плана производства"""
    return generate_unique_id('PLAN', 6)


def generate_booking_id():
    """Генерация ID для брони проживания"""
    return generate_unique_id('BOOK', 6)


def generate_explanation_id():
    """Генерация ID для пояснения"""
    return generate_unique_id('EXP', 6)


def generate_employee_id():
    """Генерация ID для сотрудника"""
    return generate_unique_id('EMP', 6)

