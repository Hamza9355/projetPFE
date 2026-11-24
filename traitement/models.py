from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver

class Document(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='documents')
    file = models.FileField(upload_to='documents/')
    ocr_text = models.TextField(blank=True, null=True)
    type_doc = models.CharField(max_length=50, blank=True, null=True)
    date_uploaded = models.DateTimeField(auto_now_add=True)
    nom = models.CharField(max_length=255, blank=True)         # Ajouté
    accepte = models.BooleanField(default=False)                # Ajouté
    fraude = models.BooleanField(default=False)                 # Ajouté

    def __str__(self):
        return self.file.name

    @classmethod
    def create_document(cls, request, nom_fichier, file, accepte, fraude):
        cls.objects.create(
            user=request.user,
            nom=nom_fichier,
            file=file,
            accepte=accepte,
            fraude=fraude,
            date_uploaded=timezone.now()
        )

class ConnexionHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    login_time = models.DateTimeField()
    logout_time = models.DateTimeField(null=True, blank=True)
    session_duration = models.DurationField(null=True, blank=True)

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    matricule = models.CharField(max_length=100, unique=True)
    cin = models.CharField(max_length=100, unique=True)
    ville = models.CharField(max_length=100, blank=True)  # Ajoute ce champ
    site_assurance = models.CharField(max_length=100, blank=True)  # Ajoute ce champ
    # ... autres champs si besoin ...



