from django.urls import path
import views

app_name = 'travel_api'

urlpatterns = [
    # API endpoints for cascading dropdowns
    path('api/countries/', views.api_get_countries, name='get_countries'),
    path('api/states/', views.api_get_states, name='get_states'),
    path('api/cities/', views.api_get_cities, name='get_cities'),
]
