from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.utils.dateparse import parse_date
from django.utils import timezone
from django.db.models import Q

from .forms import ContactForm, ListingForm, MembershipForm
from .models import Appointment, Listing, MemberProfile, NewsItem

User = get_user_model()

PRESS_LINKS = [
    {"name": "Medias24", "url": "https://medias24.com/", "tag": "Économie & entreprises"},
    {"name": "L’Économiste", "url": "https://www.leconomiste.com/", "tag": "Marchés & analyses"},
    {"name": "Le Matin", "url": "https://lematin.ma/", "tag": "Actualité nationale"},
    {"name": "Maroc PME", "url": "https://marocpme.gov.ma/", "tag": "Accompagnement des PME"},
]

ECONOMIC_NEWS_TERMS = (
    "économie", "economique", "pme", "entreprise", "entrepreneur", "business",
    "finance", "banque", "crédit", "cryptomonnaie", "bitcoin", "bourse",
    "investissement", "investit", "investisseurs", "industrie", "industriel",
    "export", "commerce", "croissance", "emploi", "recrutement",
    "salaire", "retraite", "pension", "cnss", "sécurité sociale", "fiscal",
    "impôt", "startup", "start-up", "innovation", "agriculture", "immobilier",
    "tourisme", "assurance", "appel d’offres", "logistique", "transport",
    "mines", "production", "énergie", "carburant",
    "décarbonation", "chiffre d’affaires", "artisanat", "dirham",
)


def published_economic_news():
    relevant = Q()
    for term in ECONOMIC_NEWS_TERMS:
        relevant |= Q(title__icontains=term) | Q(summary__icontains=term)
    return NewsItem.objects.filter(is_published=True, is_relevant=True).filter(relevant)


def home(request):
    articles = published_economic_news()[:3]
    return render(request, "modem/home.html", {
        "articles": articles,
        "press_links": PRESS_LINKS,
        "payment_url": getattr(settings, "MODEM_PAYMENT_URL", ""),
    })


def news(request):
    articles = published_economic_news()[:30]
    return render(request, "modem/news.html", {
        "articles": articles,
        "press_links": PRESS_LINKS,
    })


def membership(request):
    if request.user.is_authenticated and hasattr(request.user, "modem_membership"):
        return redirect("member_area")
    form = MembershipForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        try:
            validate_password(data["password"])
        except ValidationError as error:
            form.add_error("password", error)
        if form.errors:
            return render(request, "modem/membership.html", {"form": form})
        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=data["email"],
                    email=data["email"],
                    password=data["password"],
                    first_name=data["first_name"],
                    last_name=data["last_name"],
                )
                MemberProfile.objects.create(
                    user=user,
                    company=data["company"],
                    phone=data["phone"],
                    city=data["city"],
                    sector=data["sector"],
                )
                if data["appointment_date"]:
                    Appointment.objects.create(
                        user=user,
                        name=f"{data['first_name']} {data['last_name']}",
                        email=data["email"],
                        phone=data["phone"],
                        company=data["company"],
                        subject="Rendez-vous — demande d’adhésion",
                        date=data["appointment_date"],
                        slot=data["appointment_slot"],
                    )
        except IntegrityError:
            form.add_error(
                "appointment_slot",
                "Ce créneau ou cette adresse e-mail vient d’être réservé. Vérifiez vos informations.",
            )
            return render(request, "modem/membership.html", {"form": form})
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        messages.success(
            request,
            "Votre demande d’adhésion est enregistrée. L’équipe MODEM vous contactera pour la suite.",
        )
        return redirect("member_area")
    return render(request, "modem/membership.html", {"form": form})


def sign_in(request):
    error = ""
    if request.method == "POST":
        identifier = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        user_record = User.objects.filter(email__iexact=identifier).first()
        username = user_record.get_username() if user_record else identifier
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect("member_area")
        error = "Adresse e-mail ou mot de passe incorrect."
    return render(request, "modem/login.html", {"error": error})


def sign_out(request):
    if request.method == "POST":
        logout(request)
    return redirect("modem_home")


def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        try:
            Appointment.objects.create(
                user=request.user if request.user.is_authenticated else None,
                name=data["name"],
                email=data["email"],
                phone=data["phone"],
                company=data["company"],
                subject=data["subject"],
                message=data["message"],
                date=data["date"],
                slot=data["slot"],
            )
        except IntegrityError:
            form.add_error("slot", "Ce créneau vient d’être réservé. Choisissez-en un autre.")
        else:
            messages.success(request, "Votre demande de rendez-vous a bien été envoyée.")
            return redirect("modem_contact")
    return render(request, "modem/contact.html", {"form": form})


def available_slots(request):
    date = parse_date(request.GET.get("date", ""))
    if date is None:
        return JsonResponse({"error": "Choisissez une date valide."}, status=400)
    if date < timezone.localdate():
        return JsonResponse({"error": "Choisissez une date à partir d’aujourd’hui."}, status=400)
    reserved = set(
        Appointment.objects.filter(date=date)
        .exclude(status=Appointment.Status.CANCELLED)
        .values_list("slot", flat=True)
    )
    slots = [
        {"value": value, "label": label}
        for value, label in Appointment.Slot.choices
        if value not in reserved
    ]
    return JsonResponse({"slots": slots})


@login_required(login_url="modem_login")
def member_area(request):
    profile = getattr(request.user, "modem_membership", None)
    if profile is None:
        messages.info(request, "Créez une adhésion MODEM pour accéder à cet espace.")
        return redirect("membership")
    return render(request, "modem/member_area.html", {
        "profile": profile,
        "listings": profile.listings.all(),
        "opportunities": Listing.objects.filter(is_published=True).exclude(member=profile),
        "appointments": request.user.modem_appointments.all(),
        "payment_url": getattr(settings, "MODEM_PAYMENT_URL", ""),
    })


@login_required(login_url="modem_login")
def create_listing(request):
    profile = getattr(request.user, "modem_membership", None)
    if profile is None:
        messages.error(request, "Une adhésion MODEM est nécessaire pour publier une annonce.")
        return redirect("membership")
    if profile.payment_status != MemberProfile.PaymentStatus.PAID:
        messages.info(request, "La publication d’annonces est réservée aux adhérents à jour de cotisation.")
        return redirect("member_area")
    form = ListingForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        listing = form.save(commit=False)
        listing.member = profile
        listing.save()
        messages.success(request, "Annonce reçue. Elle sera visible après validation par MODEM.")
        return redirect("member_area")
    return render(request, "modem/listing_form.html", {"form": form})


def service_worker(request):
    response = HttpResponse(
        """
const CACHE = "modem-pwa-v1";
self.addEventListener("install", event => {
  event.waitUntil(caches.open(CACHE).then(cache => cache.addAll([
    "/", "/static/modem/site.css", "/static/modem/logo.png",
    "/static/modem/app-icon-192.png", "/static/modem/app-icon-512.png",
    "/static/modem/manifest.webmanifest"
  ])));
  self.skipWaiting();
});
self.addEventListener("activate", event => {
  event.waitUntil(self.clients.claim());
});
self.addEventListener("fetch", event => {
  if (event.request.method !== "GET") return;
  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin) return;
  event.respondWith(
    fetch(event.request).then(response => {
      if (response.ok && (url.pathname.startsWith("/static/") || url.pathname === "/")) {
        const copy = response.clone();
        caches.open(CACHE).then(cache => cache.put(event.request, copy));
      }
      return response;
    }).catch(async () => {
      const cached = await caches.match(event.request);
      if (cached) return cached;
      if (url.pathname === "/") {
        const cachedHome = await caches.match("/");
        if (cachedHome) return cachedHome;
      }
      return new Response("Hors ligne", {status: 503});
    })
  );
});
""",
        content_type="application/javascript",
    )
    response["Service-Worker-Allowed"] = "/"
    return response
