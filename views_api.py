# views_api.py - Add these API views to your Django app's views.py or create a separate api/views.py
# Example: travel/views.py or travel/api/views.py

from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
import json
from .models import Country, State, City


@require_http_methods(["GET"])
def api_get_countries(request):
    """
    API endpoint to fetch all countries
    
    Response format:
    {
      "success": true,
      "results": [
        { "id": "US", "text": "United States" },
        { "id": "IN", "text": "India" },
        ...
      ]
    }
    """
    search_query = request.GET.get('q', '').strip()
    
    countries = Country.objects.all()
    
    if search_query:
        countries = countries.filter(name__icontains=search_query)
    
    results = [
        {'id': country.code, 'text': country.name}
        for country in countries[:50]  # Limit to 50 results
    ]
    
    return JsonResponse({
        'success': True,
        'results': results
    })


@require_http_methods(["GET"])
def api_get_states(request):
    """
    API endpoint to fetch states for a given country
    
    Query params:
    - country_code: ISO 3166-1 alpha-2 country code (required)
    - q: Optional search query
    
    Response format:
    {
      "success": true,
      "results": [
        { "id": "CA", "text": "California" },
        { "id": "TX", "text": "Texas" },
        ...
      ]
    }
    """
    country_code = request.GET.get('country_code', '').strip().upper()
    search_query = request.GET.get('q', '').strip()
    
    if not country_code:
        return JsonResponse({'success': False, 'error': 'country_code is required'}, status=400)
    
    try:
        country = Country.objects.get(code=country_code)
    except Country.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Country not found'}, status=404)
    
    states = country.states.all()
    
    if search_query:
        states = states.filter(name__icontains=search_query)
    
    results = [
        {'id': state.code, 'text': state.name}
        for state in states[:50]
    ]
    
    return JsonResponse({
        'success': True,
        'results': results,
        'country': country.name
    })


@require_http_methods(["GET"])
def api_get_cities(request):
    """
    API endpoint to fetch cities for a given state
    
    Query params:
    - country_code: ISO 3166-1 alpha-2 country code (required)
    - state_code: State/province code (required)
    - q: Optional search query
    
    Response format:
    {
      "success": true,
      "results": [
        { "id": "los-angeles", "text": "Los Angeles" },
        { "id": "san-francisco", "text": "San Francisco" },
        ...
      ]
    }
    """
    country_code = request.GET.get('country_code', '').strip().upper()
    state_code = request.GET.get('state_code', '').strip()
    search_query = request.GET.get('q', '').strip()
    
    if not country_code or not state_code:
        return JsonResponse({
            'success': False,
            'error': 'country_code and state_code are required'
        }, status=400)
    
    try:
        state = State.objects.select_related('country').get(
            country__code=country_code,
            code=state_code
        )
    except State.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'State not found'}, status=404)
    
    cities = state.cities.all()
    
    if search_query:
        cities = cities.filter(name__icontains=search_query)
    
    results = [
        {'id': city.name, 'text': city.name}
        for city in cities[:50]
    ]
    
    return JsonResponse({
        'success': True,
        'results': results,
        'state': state.name,
        'country': state.country.name
    })
