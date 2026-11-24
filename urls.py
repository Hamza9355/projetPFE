from django.contrib.auth.views import LogoutView
from django.urls import path
from . import views  # Import views from the current directory
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # ...
    path('logout/', LogoutView.as_view(next_page='login'), name='logout'),
    path('home/', views.home, name='home'),  # Add the home path
    path('profile/', views.profile_view, name='profile'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)re