# urls.py - Add these URL patterns to your Django app's urls.py
# Example: travel/urls.py

from django.urls import path
from . import views_api

app_name = 'travel_api'

urlpatterns = [
    # API endpoints for cascading dropdowns
    path('api/countries/', views_api.api_get_countries, name='get_countries'),
    path('api/states/', views_api.api_get_states, name='get_states'),
    path('api/cities/', views_api.api_get_cities, name='get_cities'),
    
    # ... other URL patterns ...
]
