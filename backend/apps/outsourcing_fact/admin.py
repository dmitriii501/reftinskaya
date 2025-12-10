from django.contrib import admin
from .models import OutsourcingWorkFact, OutsourcingExplanation


@admin.register(OutsourcingWorkFact)
class OutsourcingWorkFactAdmin(admin.ModelAdmin):
    list_display = ['work_fact', 'penalty_amount', 'created_by', 'created_at']
    list_filter = ['created_at']
    search_fields = ['work_fact__outsourcing_operation__employee__first_name']


@admin.register(OutsourcingExplanation)
class OutsourcingExplanationAdmin(admin.ModelAdmin):
    list_display = ['explanation_code', 'explanation', 'created_by', 'created_at']
    list_filter = ['created_at']
    search_fields = ['explanation_code', 'text']

