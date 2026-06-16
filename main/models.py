import os

from django.conf import settings
from django.db import models
from django.utils import timezone
from decimal import Decimal
from PIL import Image


class Registration(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=255)
    email = models.EmailField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} ({self.user.username})"


class TravelPlan(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='travel_plans',
    )
    destination = models.CharField(max_length=255)
    start_date = models.DateField()
    end_date = models.DateField()
    travelers = models.PositiveSmallIntegerField()
    budget = models.CharField(max_length=20)
    travel_type = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.destination} ({self.start_date} - {self.end_date})"


class UserProfile(models.Model):
    """Extended profile for a user."""
    TRAVEL_PREFERENCE_CHOICES = [
        ('nature', 'Nature'),
        ('mountains', 'Mountains'),
        ('forest', 'Forest'),
        ('beach', 'Beach'),
        ('adventure', 'Adventure'),
        ('culture', 'Culture'),
        ('city', 'City'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='profiles/', null=True, blank=True)
    phone = models.CharField(max_length=32, blank=True, null=True)
    city = models.CharField(max_length=128, blank=True, null=True)
    travel_preference = models.CharField(
        max_length=32,
        choices=TRAVEL_PREFERENCE_CHOICES,
        blank=True,
        null=True,
    )
    joined_date = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Profile: {self.user.username}"

    @property
    def avatar_url(self):
        if self.avatar:
            return self.avatar.url
        return f"https://ui-avatars.com/api/?name={self.user.username}&background=0D6EFD&color=fff&size=128"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        if not self.avatar:
            return

        avatar_path = self.avatar.path
        if not os.path.exists(avatar_path):
            return

        try:
            with Image.open(avatar_path) as img:
                img_format = img.format or 'JPEG'
                max_size = (400, 400)
                img.thumbnail(max_size, Image.ANTIALIAS)

                if img_format.upper() == 'PNG':
                    if img.mode not in ('RGB', 'RGBA'):
                        img = img.convert('RGBA')
                    img.save(avatar_path, format='PNG', optimize=True)
                else:
                    if img.mode not in ('RGB', 'L'):
                        img = img.convert('RGB')
                    img.save(avatar_path, format='JPEG', quality=85, optimize=True)
        except Exception:
            pass

    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'


class Itinerary(models.Model):
    STATUS_CHOICES = (
        ('planned', 'Planned'),
        ('upcoming', 'Upcoming'),
        ('completed', 'Completed'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='itineraries')
    destination = models.CharField(max_length=255)
    destination_country = models.CharField(max_length=128, blank=True, null=True)
    destination_state = models.CharField(max_length=128, blank=True, null=True)
    destination_city = models.CharField(max_length=128, blank=True, null=True)
    start_date = models.DateField()
    end_date = models.DateField()
    days = models.PositiveSmallIntegerField()
    travelers = models.PositiveSmallIntegerField(default=1)
    # Budget can be a category (low/medium/high) or a numeric value.
    budget = models.CharField(max_length=32, blank=True, null=True)
    pdf_file = models.FileField(upload_to='itineraries/', null=True, blank=True)
    # Generated itinerary content (day-wise HTML/text)
    content = models.TextField(blank=True, null=True)
    download_count = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planned')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.destination} ({self.user.username})"


class SavedDestination(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='saved_destinations')
    name = models.CharField(max_length=255)
    image = models.ImageField(upload_to='destinations/', null=True, blank=True)
    description = models.TextField(blank=True)
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-saved_at']

    def __str__(self):
        return f"{self.name} ({self.user.username})"


class ChatHistory(models.Model):
    """Store Trip Manager AI chatbot conversation history."""
    MESSAGE_TYPES = (
        ('user', 'User'),
        ('assistant', 'Assistant'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='chat_history')
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPES)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    session_id = models.CharField(max_length=128, blank=True, null=True)

    class Meta:
        ordering = ['created_at']
        verbose_name_plural = 'Chat Histories'
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['session_id']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.message_type} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
