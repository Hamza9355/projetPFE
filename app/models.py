from django.conf import settings
from django.db import models
from django.db.models import Q


class MemberProfile(models.Model):
    class PaymentStatus(models.TextChoices):
        PENDING = "pending", "En attente"
        PAID = "paid", "Réglé"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="modem_membership",
    )
    company = models.CharField("Entreprise", max_length=180)
    phone = models.CharField("Téléphone", max_length=30)
    city = models.CharField("Ville", max_length=100)
    sector = models.CharField("Secteur d’activité", max_length=120)
    payment_status = models.CharField(
        "Cotisation", max_length=10, choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
    )
    created_at = models.DateTimeField("Date d’adhésion", auto_now_add=True)

    def __str__(self):
        return f"{self.company} ({self.user.email})"


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "À confirmer"
        CONFIRMED = "confirmed", "Confirmé"
        CANCELLED = "cancelled", "Annulé"

    class Slot(models.TextChoices):
        MORNING_1 = "09:00", "09:00 – 09:30"
        MORNING_2 = "09:30", "09:30 – 10:00"
        MORNING_3 = "10:00", "10:00 – 10:30"
        MORNING_4 = "10:30", "10:30 – 11:00"
        AFTERNOON_1 = "14:00", "14:00 – 14:30"
        AFTERNOON_2 = "14:30", "14:30 – 15:00"
        AFTERNOON_3 = "15:00", "15:00 – 15:30"
        AFTERNOON_4 = "15:30", "15:30 – 16:00"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="modem_appointments",
    )
    name = models.CharField("Nom complet", max_length=160)
    email = models.EmailField("E-mail")
    phone = models.CharField("Téléphone", max_length=30)
    company = models.CharField("Entreprise", max_length=180, blank=True)
    subject = models.CharField("Objet", max_length=180, blank=True)
    message = models.TextField("Message", blank=True)
    date = models.DateField("Date souhaitée")
    slot = models.CharField("Créneau", max_length=5, choices=Slot.choices)
    status = models.CharField(
        "État", max_length=10, choices=Status.choices, default=Status.PENDING,
    )
    created_at = models.DateTimeField("Reçu le", auto_now_add=True)

    class Meta:
        ordering = ["date", "slot"]
        constraints = [
            models.UniqueConstraint(
                fields=["date", "slot"],
                condition=~Q(status="cancelled"),
                name="unique_modem_appointment_slot",
            ),
        ]

    def __str__(self):
        return f"{self.name} — {self.date} à {self.slot}"


class Listing(models.Model):
    class Category(models.TextChoices):
        TENDER = "tender", "Appel d’offres"
        QUOTE = "quote", "Demande de devis"
        JOB = "job", "Recrutement"
        PARTNERSHIP = "partnership", "Partenariat"

    member = models.ForeignKey(
        MemberProfile, on_delete=models.CASCADE, related_name="listings",
    )
    category = models.CharField("Type d’annonce", max_length=20, choices=Category.choices)
    title = models.CharField("Titre", max_length=180)
    description = models.TextField("Description")
    city = models.CharField("Ville", max_length=100)
    contact_email = models.EmailField("E-mail de contact")
    is_published = models.BooleanField("Publiée", default=False)
    created_at = models.DateTimeField("Créée le", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class NewsItem(models.Model):
    title = models.CharField("Titre", max_length=300)
    url = models.URLField("Lien de l’article", unique=True, max_length=1000)
    source = models.CharField("Média", max_length=100)
    summary = models.TextField("Extrait", blank=True)
    published_at = models.DateTimeField("Date de publication", null=True, blank=True)
    imported_at = models.DateTimeField("Importée le", auto_now_add=True)
    is_published = models.BooleanField("Visible", default=True)
    is_relevant = models.BooleanField("Liée aux PME et à l’économie", default=True)

    class Meta:
        ordering = ["-published_at", "-imported_at"]

    def __str__(self):
        return self.title
