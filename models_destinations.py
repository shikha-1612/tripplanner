# models.py - Add these models to your Django app's models.py
# Example: travel/models.py

from django.db import models

class Country(models.Model):
    """Represents a country worldwide"""
    code = models.CharField(max_length=2, unique=True, primary_key=True)  # ISO 3166-1 alpha-2
    name = models.CharField(max_length=100, unique=True, db_index=True)
    flag_emoji = models.CharField(max_length=5, blank=True, help_text="Unicode emoji flag")
    
    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Countries'
    
    def __str__(self):
        return self.name


class State(models.Model):
    """Represents a state/province/region within a country"""
    code = models.CharField(max_length=10)  # ISO 3166-2 suffix
    name = models.CharField(max_length=100, db_index=True)
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='states')
    
    class Meta:
        ordering = ['country', 'name']
        unique_together = ['country', 'code']
        indexes = [
            models.Index(fields=['country', 'name']),
        ]
    
    def __str__(self):
        return f"{self.name}, {self.country.name}"


class City(models.Model):
    """Represents a city/major destination within a state"""
    name = models.CharField(max_length=100, db_index=True)
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='cities')
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='cities')
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    population = models.IntegerField(null=True, blank=True)
    is_major_city = models.BooleanField(default=False, help_text="Mark major tourist destinations")
    
    class Meta:
        ordering = ['state', 'name']
        unique_together = ['state', 'name']
        indexes = [
            models.Index(fields=['state', 'name']),
            models.Index(fields=['country', 'name']),
        ]
    
    def __str__(self):
        return f"{self.name}, {self.state.name}"


class TravelItinerary(models.Model):
    """Enhanced travel itinerary model to store destination details"""
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, related_name='itineraries')
    
    # Destination (now with Country, State, City hierarchy)
    country = models.ForeignKey(Country, on_delete=models.SET_NULL, null=True)
    state = models.ForeignKey(State, on_delete=models.SET_NULL, null=True)
    city = models.ForeignKey(City, on_delete=models.SET_NULL, null=True)
    
    # Trip details
    start_date = models.DateField()
    end_date = models.DateField()
    num_travelers = models.IntegerField(default=1)
    budget_range = models.CharField(
        max_length=20,
        choices=[('low', 'Budget'), ('medium', 'Moderate'), ('high', 'Luxury')],
        default='medium'
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        destination = f"{self.city.name}, {self.state.name}, {self.country.name}" if self.city else "No destination"
        return f"{destination} ({self.start_date} to {self.end_date})"
