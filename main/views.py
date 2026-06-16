import os

import logging
import os

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Avg, Max, Min
from django.shortcuts import get_object_or_404, redirect, render
from django.http import HttpResponseRedirect, HttpResponse, JsonResponse
from django.urls import reverse
from django.utils import timezone

from .models import Registration, TravelPlan, UserProfile, Itinerary, SavedDestination
from .forms import ProfileForm, UserUpdateForm
from .forms import ItineraryForm
from .location_service import get_countries, get_states, get_cities
from django.core.files.base import ContentFile
import io
from datetime import timedelta

logger = logging.getLogger(__name__)

User = get_user_model()


def home(request):
    return render(request, 'home.html')


def about(request):
    return render(request, 'about.html')


def contact(request):
    return render(request, 'contact.html')


def planner(request):
    # Show planner form. Itinerary generation happens in `generate_itinerary` view.
    form = ItineraryForm()
    countries = get_countries()
    return render(request, 'planner.html', {
        'form': form,
        'countries': countries,
        'selected_country': '',
        'selected_state': '',
        'selected_city': '',
        'states': [],
        'cities': [],
    })


@login_required
def generate_itinerary(request):
    if request.method != 'POST':
        return redirect('planner')

    form = ItineraryForm(request.POST)
    selected_country = request.POST.get('country', '').upper().strip()
    selected_state = request.POST.get('state', '').upper().strip()
    selected_city = request.POST.get('city', '').strip()
    states = get_states(selected_country) if selected_country else []
    cities = get_cities(selected_country, selected_state) if selected_country and selected_state else []

    if not form.is_valid():
        messages.error(request, 'Please correct the errors in the form.')
        return render(request, 'planner.html', {
            'form': form,
            'countries': get_countries(),
            'selected_country': selected_country,
            'selected_state': selected_state,
            'selected_city': selected_city,
            'states': states,
            'cities': cities,
        })

    data = form.cleaned_data
    start_date = data['start_date']
    end_date = data['end_date']
    if end_date < start_date:
        form.add_error('end_date', 'End date must be on or after start date.')
        return render(request, 'planner.html', {
            'form': form,
            'countries': get_countries(),
            'selected_country': selected_country,
            'selected_state': selected_state,
            'selected_city': selected_city,
            'states': states,
            'cities': cities,
        })

    days = (end_date - start_date).days + 1

    # Simple itinerary generation: placeholder activities per day
    activities = [
        'Arrival and hotel check-in',
        'City sightseeing and local market visit',
        'Popular attraction visit and local cuisine',
        'Outdoor activity / nature exploration',
        'Leisure day or optional tours',
        'Departure preparations and shopping',
    ]

    day_lines = []
    for i in range(days):
        activity = activities[i % len(activities)]
        day_lines.append(f"Day {i+1} ({(start_date + timedelta(days=i)).strftime('%Y-%m-%d')}): {activity}")

    content = "\n".join(day_lines)

    destination_text = f"{data['city']}, {data['state']}, {data['country']}"
    itin = Itinerary.objects.create(
        user=request.user,
        destination=destination_text,
        destination_country=data['country'],
        destination_state=data['state'],
        destination_city=data['city'],
        start_date=start_date,
        end_date=end_date,
        days=days,
        travelers=data['travelers'],
        budget=data['budget'],
        pdf_file=None,
        content=content,
        status='planned',
    )

    # Generate PDF using reportlab (import at runtime so missing package doesn't break module import)
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas

        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter
        y = height - 72
        p.setFont('Helvetica-Bold', 16)
        p.drawString(72, y, f"Itinerary — {itin.destination}")
        y -= 30
        p.setFont('Helvetica', 10)
        p.drawString(72, y, f"User: {request.user.get_full_name() or request.user.username}")
        y -= 16
        p.drawString(72, y, f"Dates: {start_date} to {end_date} ({days} days)")
        y -= 16
        p.drawString(72, y, f"Travelers: {data['travelers']}    Budget: {data['budget']}")
        y -= 24
        p.setFont('Helvetica-Bold', 12)
        p.drawString(72, y, 'Day-wise Schedule:')
        y -= 18
        p.setFont('Helvetica', 10)
        for line in day_lines:
            if y < 72:
                p.showPage()
                y = height - 72
                p.setFont('Helvetica', 10)
            p.drawString(80, y, line)
            y -= 14

        p.showPage()
        p.save()
        pdf_bytes = buffer.getvalue()
        buffer.close()

        filename = f"itinerary_{itin.pk}.pdf"
        itin.pdf_file.save(filename, ContentFile(pdf_bytes))
        itin.save()
    except ImportError as e:
        logger.exception('ReportLab is not installed; PDF generation failed.')
        messages.warning(request, 'Itinerary created but PDF generation failed because ReportLab is missing. Install reportlab to enable PDFs.')
    except Exception:
        logger.exception('Itinerary PDF generation failed.')
        messages.warning(request, 'Itinerary created, but PDF generation failed. Check server logs for details.')

    messages.success(request, 'Itinerary generated successfully.')
    return redirect('itinerary_detail', pk=itin.pk)


def itinerary(request):
    return render(request, 'itinerary.html')


@login_required
def dashboard(request):
    user = request.user

    # Ensure profile exists (create-on-read)
    profile, _ = UserProfile.objects.get_or_create(user=user, defaults={'joined_date': user.date_joined})

    # Quick stats
    total_trips = Itinerary.objects.filter(user=user).count()
    saved_places = SavedDestination.objects.filter(user=user).count()
    pdf_downloads = Itinerary.objects.filter(user=user).aggregate(total_downloads=Sum('download_count'))['total_downloads'] or 0

    # Budget aggregations are not available for categorical budgets; keep placeholders
    total_budget = 0
    avg_budget = 0
    max_budget = 0
    min_budget = 0

    recent_itineraries = Itinerary.objects.filter(user=user).order_by('-created_at')[:6]
    saved_destinations = SavedDestination.objects.filter(user=user)[:8]

    # Travel tip (placeholder list)
    tips = [
        'Always keep digital copies of important travel documents and booking confirmations.',
        'Pack a small first-aid kit for minor emergencies.',
        'Notify your bank about travel dates to avoid card blocks.',
        'Download offline maps for areas with limited connectivity.'
    ]

    import random
    travel_tip = random.choice(tips)

    context = {
        'profile': profile,
        'total_trips': total_trips,
        'saved_places': saved_places,
        'pdf_downloads': pdf_downloads,
        'total_budget': total_budget,
        'avg_budget': avg_budget,
        'max_budget': max_budget,
        'min_budget': min_budget,
        'recent_itineraries': recent_itineraries,
        'saved_destinations': saved_destinations,
        'travel_tip': travel_tip,
    }

    return render(request, 'dashboard.html', context)


def login_view(request):
    # Handle login POST and redirect to the user dashboard on success.
    if request.method == 'POST':
        username_or_email = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        remember = request.POST.get('remember')

        user = authenticate(request, username=username_or_email, password=password)

        # If authentication with username failed, try interpreting the input as email
        if user is None:
            try:
                possible = User.objects.get(email__iexact=username_or_email)
            except User.DoesNotExist:
                possible = None
            if possible:
                user = authenticate(request, username=possible.username, password=password)

        if user is not None:
            login(request, user)
            # Handle "remember me" — session expires on browser close if not checked
            if not remember:
                request.session.set_expiry(0)
            else:
                request.session.set_expiry(None)

            # Save login metadata in session
            request.session['login_username'] = user.username
            request.session['login_time'] = timezone.now().strftime('%Y-%m-%d %H:%M:%S')
            request.session['remember_me'] = bool(remember)

            # Respect next parameter if present
            next_url = request.GET.get('next') or request.POST.get('next') or reverse('dashboard')
            return redirect(next_url)

        messages.error(request, 'Invalid credentials. Please try again.')
        return render(request, 'login.html', {
            'username': username_or_email,
            'remember': bool(remember),
        })

    return render(request, 'login.html', {'remember': False})


def register(request):
    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip()
        username = request.POST.get('username', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')

        if not (full_name and email and username and password1 and password2):
            messages.error(request, 'Please fill in all registration fields.')
            return redirect('register')

        if password1 != password2:
            messages.error(request, 'Passwords do not match. Please try again.')
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'That username is already taken. Please choose another.')
            return redirect('register')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'That email is already registered. Please use another email address.')
            return redirect('register')

        user = User.objects.create_user(username=username, email=email, password=password1)
        user.first_name = full_name
        user.save()

        Registration.objects.create(user=user, full_name=full_name, email=email)
        UserProfile.objects.get_or_create(user=user, defaults={'joined_date': user.date_joined})

        messages.success(request, '✅ Registration successful! Your account has been created. You can now log in and start planning your amazing journeys.')
        return redirect('login')

    return render(request, 'register.html')


def admin_panel(request):
    return render(request, 'admin_panel.html')


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


@login_required
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user, defaults={'joined_date': request.user.date_joined})
    return render(request, 'profile.html', {'profile': profile})


@login_required
def edit_profile(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user, defaults={'joined_date': request.user.date_joined})
    old_avatar_name = None

    if request.method == 'POST':
        if profile.avatar and request.FILES.get('avatar'):
            old_avatar_name = profile.avatar.name

        uform = UserUpdateForm(request.POST, instance=request.user)
        pform = ProfileForm(request.POST, request.FILES, instance=profile)
        if uform.is_valid() and pform.is_valid():
            uform.save()
            pform.save()

            if old_avatar_name and profile.avatar.name != old_avatar_name:
                old_avatar_path = os.path.join(settings.MEDIA_ROOT, old_avatar_name)
                if os.path.exists(old_avatar_path):
                    try:
                        os.remove(old_avatar_path)
                    except OSError:
                        pass

            messages.success(request, 'Your profile has been updated successfully.')
            return redirect('dashboard')
        messages.error(request, 'Please fix the errors below before saving your profile.')
    else:
        uform = UserUpdateForm(instance=request.user)
        pform = ProfileForm(instance=profile)

    return render(request, 'edit_profile.html', {
        'uform': uform,
        'pform': pform,
        'profile': profile,
    })


@login_required
def saved_destinations_view(request):
    items = SavedDestination.objects.filter(user=request.user)
    return render(request, 'saved_destinations.html', {'saved_destinations': items})


def api_location_countries(request):
    countries = get_countries()
    return JsonResponse({'countries': countries})


def api_location_states(request):
    country_code = request.GET.get('country_code', '').upper().strip()
    if not country_code:
        return JsonResponse({'error': 'country_code is required.'}, status=400)
    states = get_states(country_code)
    return JsonResponse({'states': states})


def api_location_cities(request):
    country_code = request.GET.get('country_code', '').upper().strip()
    state_code = request.GET.get('state_code', '').upper().strip()
    if not country_code or not state_code:
        return JsonResponse({'error': 'country_code and state_code are required.'}, status=400)
    cities = get_cities(country_code, state_code)
    return JsonResponse({'cities': cities})


@login_required
def itinerary_detail(request, pk):
    itin = get_object_or_404(Itinerary, pk=pk, user=request.user)
    return render(request, 'itinerary_detail.html', {'itinerary': itin})


@login_required
def itinerary_download(request, pk):
    itin = get_object_or_404(Itinerary, pk=pk, user=request.user)
    if itin.pdf_file:
        # increment download count
        itin.download_count = itin.download_count + 1
        itin.save(update_fields=['download_count'])
        return HttpResponseRedirect(itin.pdf_file.url)
    messages.error(request, 'PDF not available for this itinerary.')
    return redirect('dashboard')
