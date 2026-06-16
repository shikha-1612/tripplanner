# MIGRATION GUIDE - Django Models Setup
# Quick guide to implement the destination models

## CREATE MIGRATION

After copying the models to travel/models.py, run:

```bash
python manage.py makemigrations travel
python manage.py migrate travel
```

Expected output:
```
Migrations for 'travel':
  travel/migrations/XXXX_initial.py
    - Create model Country
    - Create model State
    - Create model City
    - Create model TravelItinerary (or AlterModel if already exists)
    - Add index on (country, name) of model 'state'
    - Add index on (state, name) of model 'city'
    - Add index on (country, name) of model 'city'
    - Add constraint unique_country_state on model 'state'
    - Add constraint unique_state_city on model 'city'

Operations to perform:
  Apply migrations for app 'travel': travel.XXXX_initial

Running migrations:
  Applying travel.XXXX_initial... OK
```

## LOAD DATA

After creating tables, populate them with real destination data:

```bash
python manage.py load_destinations
```

Expected output:
```
Loading destination data...
Successfully loaded:
  - 6 countries
  - 18 states/provinces
  - 67 cities
```

## VERIFY IN ADMIN

1. Start development server: `python manage.py runserver`
2. Go to: http://localhost:8000/admin/
3. Login with superuser credentials
4. You should see:
   - Countries (6 entries)
   - States (18 entries)
   - Cities (67 entries)
   - Travel Itineraries (if any exist)

## UPDATE ADMIN.PY

Add the admin registration code from admin_models.py to your travel/admin.py file.

This allows you to:
- View and filter destinations
- Add/edit countries, states, cities from Django admin
- Search destinations by name
- See relationship counts

## VERIFY APIS WORK

Open your browser and test the API endpoints:

1. Get countries:
   http://localhost:8000/api/countries/

2. Get states (for India):
   http://localhost:8000/api/states/?country_code=IN

3. Get cities (for Uttar Pradesh):
   http://localhost:8000/api/cities/?country_code=IN&state_code=UP

## TEST THE FORM

1. Go to the planner page: http://localhost:8000/planner/
2. Select a country from the dropdown
3. Wait for states to load automatically
4. Select a state from the dropdown
5. Wait for cities to load automatically
6. Select a city
7. Complete the form and submit

You should see:
✓ Loading spinners when fetching data
✓ Dropdowns populate without page reload
✓ Budget estimate updates in real-time
✓ Form submits only when all fields are valid

## TROUBLESHOOTING

If dropdowns don't populate:
1. Check browser console for JavaScript errors (F12)
2. Check network tab for failed API requests
3. Verify URL patterns are correct in urls.py
4. Verify API views are importing models correctly
5. Run `python manage.py shell` and test queries manually:
   ```python
   from travel.models import Country, State, City
   Country.objects.count()  # Should be > 0
   ```

## DATABASE STRUCTURE VERIFICATION

Run this in Django shell to verify data:

```bash
python manage.py shell
```

```python
from travel.models import Country, State, City

# Check data was loaded
print(f"Total countries: {Country.objects.count()}")
print(f"Total states: {State.objects.count()}")
print(f"Total cities: {City.objects.count()}")

# Check relationships work
india = Country.objects.get(code='IN')
print(f"States in India: {india.states.count()}")

uttar_pradesh = State.objects.get(country=india, code='UP')
print(f"Cities in UP: {uttar_pradesh.cities.count()}")
print(f"Cities: {', '.join(c.name for c in uttar_pradesh.cities.all())}")
```

Expected output:
```
Total countries: 6
Total states: 18
Total cities: 67
States in India: 4
Cities in UP: 5
Cities: Lucknow, Kanpur, Varanasi, Agra, Meerut
```

## CLEAN UP (if needed)

To reset and reload data:

```bash
python manage.py load_destinations --clear
```

This removes all destinations and reloads the sample data.

## NEXT STEPS

After verifying everything works:

1. Update production data source
   - Replace sample data with real worldwide destinations
   - Use REST Countries API or database dump
   - Add popular tourist cities

2. Optimize for production
   - Add database caching
   - Set up read replicas for APIs
   - Implement rate limiting

3. Add advanced features
   - Search as you type (with debouncing)
   - Map visualization
   - Popular destinations ranking
   - Seasonal recommendations

═══════════════════════════════════════════════════════════════════════════════
