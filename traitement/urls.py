from django.urls import path
from . import views
from traitement.views import chatbot_api
from django.contrib.auth.views import LogoutView, LoginView
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.accueil, name='accueil'),  # page d'accueil par défaut

    path('logout/', LogoutView.as_view(), name='logout'),  # <-- MODIFIÉE
    path('register/', views.register_view, name='register'),
    path('agent-ia-api/', views.agent_ia_api, name='agent_ia_api'),
    path('home/', views.home, name='home'),  # <
    path('ocr-upload/', views.ocr_upload, name='ocr_upload'),  # <-- AJOUTE CETTE LIGNE
    path("chatbot-api/", chatbot_api, name="chatbot_api"),
    path('profile/', views.profile_view, name='profile'),
    path('password_reset/', auth_views.PasswordResetView.as_view(template_name='traitement/password_reset.html'), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='traitement/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='traitement/password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='traitement/password_reset_complete.html'), name='password_reset_complete'),
    path('newpassword/', views.newpassword_view, name='newpassword'),
   
    path('login/', auth_views.LoginView.as_view(template_name='traitement/login.html'), name='login'),
    # ... autres routes ...
]



