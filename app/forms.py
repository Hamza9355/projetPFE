from django import forms
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import Appointment, Listing

User = get_user_model()


class MembershipForm(forms.Form):
    first_name = forms.CharField(label="Prénom", max_length=150)
    last_name = forms.CharField(label="Nom", max_length=150)
    email = forms.EmailField(label="E-mail professionnel")
    company = forms.CharField(label="Entreprise", max_length=180)
    phone = forms.CharField(label="Téléphone", max_length=30)
    city = forms.CharField(label="Ville", max_length=100)
    sector = forms.CharField(label="Secteur d’activité", max_length=120)
    password = forms.CharField(
        label="Mot de passe", min_length=8, widget=forms.PasswordInput,
        help_text="8 caractères minimum.",
    )
    password_confirmation = forms.CharField(
        label="Confirmer le mot de passe", widget=forms.PasswordInput,
    )
    appointment_date = forms.DateField(
        label="Date du rendez-vous", required=False,
        widget=forms.DateInput(attrs={"type": "date", "data-slot-date": ""}),
    )
    appointment_slot = forms.ChoiceField(
        label="Créneau", required=False, choices=[("", "Choisir un créneau")]
        + list(Appointment.Slot.choices),
        widget=forms.Select(attrs={"data-slot-select": ""}),
    )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if len(email) > 150:
            raise ValidationError("Cette adresse e-mail est trop longue pour créer un compte.")
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("Un compte existe déjà avec cette adresse e-mail.")
        return email

    def clean_appointment_date(self):
        date = self.cleaned_data.get("appointment_date")
        if date and date < timezone.localdate():
            raise ValidationError("Choisissez une date à partir d’aujourd’hui.")
        return date

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("password") != cleaned.get("password_confirmation"):
            self.add_error("password_confirmation", "Les mots de passe ne correspondent pas.")
        date, slot = cleaned.get("appointment_date"), cleaned.get("appointment_slot")
        if bool(date) != bool(slot):
            self.add_error("appointment_date", "Choisissez une date et un créneau, ou laissez les deux vides.")
        if date and slot and Appointment.objects.filter(date=date, slot=slot).exclude(
            status=Appointment.Status.CANCELLED
        ).exists():
            self.add_error("appointment_slot", "Ce créneau vient d’être réservé. Choisissez-en un autre.")
        return cleaned


class ContactForm(forms.Form):
    name = forms.CharField(label="Nom complet", max_length=160)
    email = forms.EmailField(label="E-mail")
    phone = forms.CharField(label="Téléphone", max_length=30)
    company = forms.CharField(label="Entreprise", max_length=180, required=False)
    subject = forms.CharField(label="Objet de votre demande", max_length=180)
    message = forms.CharField(label="Votre message", widget=forms.Textarea(attrs={"rows": 4}))
    date = forms.DateField(
        label="Date souhaitée",
        widget=forms.DateInput(attrs={"type": "date", "data-slot-date": ""}),
    )
    slot = forms.ChoiceField(
        label="Créneau souhaité",
        choices=[("", "Sélectionner une date d’abord")] + list(Appointment.Slot.choices),
        widget=forms.Select(attrs={"data-slot-select": ""}),
    )

    def clean_date(self):
        date = self.cleaned_data["date"]
        if date < timezone.localdate():
            raise ValidationError("Choisissez une date à partir d’aujourd’hui.")
        return date

    def clean(self):
        cleaned = super().clean()
        date, slot = cleaned.get("date"), cleaned.get("slot")
        if date and slot and Appointment.objects.filter(date=date, slot=slot).exclude(
            status=Appointment.Status.CANCELLED
        ).exists():
            self.add_error("slot", "Ce créneau est déjà réservé. Choisissez-en un autre.")
        return cleaned


class ListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = ["category", "title", "description", "city", "contact_email"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["contact_email"].label = "E-mail de contact"
