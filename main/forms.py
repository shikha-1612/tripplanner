from django import forms
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from .models import UserProfile
from django import forms as django_forms
from .models import Itinerary

User = get_user_model()

TRAVEL_PREFERENCE_CHOICES = [
    ('', 'Choose preference'),
    ('nature', 'Nature'),
    ('mountains', 'Mountains'),
    ('forest', 'Forest'),
    ('beach', 'Beach'),
    ('adventure', 'Adventure'),
    ('culture', 'Culture'),
    ('city', 'City'),
]


class UserUpdateForm(forms.ModelForm):
    first_name = forms.CharField(
        label='Full Name',
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full name'}),
    )
    username = forms.CharField(
        label='Username',
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
    )
    email = forms.EmailField(
        label='Email Address',
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email address'}),
    )

    class Meta:
        model = User
        fields = ['first_name', 'username', 'email']

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if User.objects.exclude(pk=self.instance.pk).filter(email__iexact=email).exists():
            raise ValidationError('That email address is already registered.')
        return email

    def clean_username(self):
        username = self.cleaned_data.get('username', '').strip()
        if User.objects.exclude(pk=self.instance.pk).filter(username__iexact=username).exists():
            raise ValidationError('That username is already taken.')
        return username


class ProfileForm(forms.ModelForm):
    avatar = forms.ImageField(
        required=False,
        widget=forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'image/jpeg,image/png'}),
        label='Profile Picture',
    )
    travel_preference = forms.ChoiceField(
        choices=TRAVEL_PREFERENCE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Travel Preference',
    )

    class Meta:
        model = UserProfile
        fields = ['avatar', 'phone', 'city', 'travel_preference']
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone number'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'}),
        }

    def clean_avatar(self):
        avatar = self.cleaned_data.get('avatar')
        if avatar:
            content_type = avatar.content_type
            if content_type not in ['image/jpeg', 'image/png']:
                raise ValidationError('Only JPG, JPEG, and PNG files are allowed.')
            if avatar.size > 2 * 1024 * 1024:
                raise ValidationError('Image size should be 2MB or less.')
        return avatar


class ItineraryForm(django_forms.Form):
    country = django_forms.CharField(
        max_length=128,
        widget=django_forms.Select(attrs={'class':'form-select', 'id':'id_country'}),
        label='Country',
    )
    state = django_forms.CharField(
        max_length=128,
        widget=django_forms.Select(attrs={'class':'form-select', 'id':'id_state'}),
        label='State / Province',
    )
    city = django_forms.CharField(
        max_length=128,
        widget=django_forms.Select(attrs={'class':'form-select', 'id':'id_city'}),
        label='City',
    )
    start_date = django_forms.DateField(widget=django_forms.DateInput(attrs={'type':'date','class':'form-control', 'id':'id_start'}))
    end_date = django_forms.DateField(widget=django_forms.DateInput(attrs={'type':'date','class':'form-control', 'id':'id_end'}))
    travelers = django_forms.IntegerField(min_value=1, max_value=50, widget=django_forms.NumberInput(attrs={'class':'form-control', 'id':'id_travelers'}))
    budget = django_forms.ChoiceField(
        choices=[('low','Under $1000'),('medium','$1000-$3000'),('high','Above $3000')],
        widget=django_forms.Select(attrs={'class':'form-select', 'id':'id_budget'}),
    )

    def clean(self):
        cleaned_data = super().clean()
        if not cleaned_data.get('country'):
            self.add_error('country', 'Please select a country.')
        if not cleaned_data.get('state'):
            self.add_error('state', 'Please select a state or province.')
        if not cleaned_data.get('city'):
            self.add_error('city', 'Please select a city.')
        return cleaned_data
