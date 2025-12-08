from django.contrib import admin
from .models import AccommodationPlace, AccommodationBooking


@admin.register(AccommodationPlace)
class AccommodationPlaceAdmin(admin.ModelAdmin):
    list_display = ['name', 'address', 'capacity', 'price_per_day', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'address']


@admin.register(AccommodationBooking)
class AccommodationBookingAdmin(admin.ModelAdmin):
    list_display = ['booking_id', 'employee', 'place', 'check_in_date', 'check_out_date', 'status', 'total_cost', 'created_by']
    list_filter = ['status', 'check_in_date', 'created_at']
    search_fields = ['booking_id', 'employee__first_name', 'employee__last_name']
    date_hierarchy = 'check_in_date'

