# admin.py - Register models for Django admin
# Add this to travel/admin.py

from django.contrib import admin
from .models import Country, State, City, TravelItinerary


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    """Admin interface for Country model"""
    list_display = ('code', 'name', 'flag_emoji', 'state_count')
    list_filter = ('name',)
    search_fields = ('name', 'code')
    readonly_fields = ('code',)
    
    def state_count(self, obj):
        """Display count of states in this country"""
        return obj.states.count()
    state_count.short_description = 'Number of States/Provinces'


@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    """Admin interface for State model"""
    list_display = ('name', 'country', 'code', 'city_count')
    list_filter = ('country', 'name')
    search_fields = ('name', 'country__name')
    readonly_fields = ('country',)
    
    def city_count(self, obj):
        """Display count of cities in this state"""
        return obj.cities.count()
    city_count.short_description = 'Number of Cities'


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    """Admin interface for City model"""
    list_display = ('name', 'state', 'country', 'is_major_city', 'population')
    list_filter = ('country', 'state', 'is_major_city')
    search_fields = ('name', 'state__name', 'country__name')
    readonly_fields = ('country',)
    
    fieldsets = (
        ('Location', {
            'fields': ('name', 'state', 'country')
        }),
        ('Details', {
            'fields': ('is_major_city', 'population', 'latitude', 'longitude')
        }),
    )


@admin.register(TravelItinerary)
class TravelItineraryAdmin(admin.ModelAdmin):
    """Admin interface for TravelItinerary model"""
    list_display = ('user', 'destination_display', 'start_date', 'end_date', 'num_travelers', 'budget_range', 'created_at')
    list_filter = ('budget_range', 'created_at', 'start_date')
    search_fields = ('user__username', 'city__name', 'state__name', 'country__name')
    readonly_fields = ('created_at', 'updated_at', 'user')
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('User', {
            'fields': ('user',)
        }),
        ('Destination', {
            'fields': ('country', 'state', 'city'),
            'classes': ('collapse',)
        }),
        ('Trip Details', {
            'fields': ('start_date', 'end_date', 'num_travelers', 'budget_range')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def destination_display(self, obj):
        """Display full destination path"""
        if obj.city:
            return f"{obj.city.name}, {obj.state.name}, {obj.country.name}"
        return "No destination selected"
    destination_display.short_description = 'Destination'
    
    def get_readonly_fields(self, request, obj=None):
        """Make more fields readonly when editing existing objects"""
        if obj:  # Editing existing object
            return self.readonly_fields + ('country', 'state', 'city', 'start_date', 'end_date')
        return self.readonly_fields
