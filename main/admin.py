from django.contrib import admin

from .models import Registration, TravelPlan, UserProfile, Itinerary, SavedDestination


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user', 'email', 'created_at')
    search_fields = ('full_name', 'email', 'user__username')
    readonly_fields = ('created_at',)


@admin.register(TravelPlan)
class TravelPlanAdmin(admin.ModelAdmin):
    list_display = ('destination', 'user', 'start_date', 'end_date', 'travelers', 'budget', 'travel_type', 'created_at')
    list_filter = ('budget', 'travel_type', 'start_date', 'end_date')
    search_fields = ('destination', 'user__username')
    readonly_fields = ('created_at',)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'city', 'travel_preference', 'joined_date')
    search_fields = ('user__username', 'phone', 'city')


@admin.register(Itinerary)
class ItineraryAdmin(admin.ModelAdmin):
    list_display = ('destination', 'user', 'start_date', 'end_date', 'days', 'budget', 'status', 'download_count', 'created_at')
    list_filter = ('status', 'start_date')
    search_fields = ('destination', 'user__username')


@admin.register(SavedDestination)
class SavedDestinationAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'saved_at')
    search_fields = ('name', 'user__username')
