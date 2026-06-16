from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('planner/', views.planner, name='planner'),
    path('itinerary/', views.itinerary, name='itinerary'),
    path('generate-itinerary/', views.generate_itinerary, name='generate_itinerary'),
    path('itinerary/<int:pk>/', views.itinerary_detail, name='itinerary_detail'),
    path('itinerary/<int:pk>/download/', views.itinerary_download, name='itinerary_download'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('userdashboard/', views.dashboard, name='userdashboard'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register, name='register'),
    path('admin-panel/', views.admin_panel, name='admin_panel'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('edit-profile/', views.edit_profile, name='edit_profile_alias'),
    path('saved-destinations/', views.saved_destinations_view, name='saved_destinations'),
]
