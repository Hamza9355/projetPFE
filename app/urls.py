from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="modem_home"),
    path("adhesion/", views.membership, name="membership"),
    path("connexion/", views.sign_in, name="modem_login"),
    path("deconnexion/", views.sign_out, name="modem_logout"),
    path("contact/", views.contact, name="modem_contact"),
    path("contact/creneaux/", views.available_slots, name="available_slots"),
    path("actualites/", views.news, name="modem_news"),
    path("espace-adherent/", views.member_area, name="member_area"),
    path("espace-adherent/annonces/nouvelle/", views.create_listing, name="create_listing"),
    path("service-worker.js", views.service_worker, name="service_worker"),
]
