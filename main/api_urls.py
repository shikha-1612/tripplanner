from django.urls import path
from . import views

app_name = 'travel_api'

urlpatterns = [
    path('api/locations/countries/', views.api_location_countries, name='get_countries'),
    path('api/locations/states/', views.api_location_states, name='get_states'),
    path('api/locations/cities/', views.api_location_cities, name='get_cities'),
]
