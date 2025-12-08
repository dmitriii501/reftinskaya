from django.contrib import admin
from .models import Employee, EmployeeDocument


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['employee_id', 'last_name', 'first_name', 'phone', 'status', 'is_archived', 'created_at']
    list_filter = ['status', 'is_archived', 'citizenship', 'needs_accommodation', 'created_at']
    search_fields = ['employee_id', 'first_name', 'last_name', 'middle_name', 'phone']
    date_hierarchy = 'created_at'


@admin.register(EmployeeDocument)
class EmployeeDocumentAdmin(admin.ModelAdmin):
    list_display = ['employee', 'document_type', 'document_number', 'issue_date', 'expiry_date']
    list_filter = ['document_type', 'issue_date']
    search_fields = ['employee__first_name', 'employee__last_name', 'document_number']

