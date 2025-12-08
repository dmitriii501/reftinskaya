from django.contrib import admin
from .models import WorkFact, Explanation


@admin.register(WorkFact)
class WorkFactAdmin(admin.ModelAdmin):
    list_display = ['outsourcing_operation', 'work_date', 'start_time', 'end_time', 'penalty_amount', 'created_by', 'created_at']
    list_filter = ['work_date', 'created_at']
    search_fields = ['outsourcing_operation__employee__first_name', 'outsourcing_operation__employee__last_name']
    date_hierarchy = 'work_date'


@admin.register(Explanation)
class ExplanationAdmin(admin.ModelAdmin):
    list_display = ['explanation_id', 'work_fact', 'created_by', 'created_at']
    list_filter = ['created_at']
    search_fields = ['explanation_id', 'text']

