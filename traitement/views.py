from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from .models import Profile
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import FileSystemStorage
from django.utils import timezone
import json
from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.dispatch import receiver
import os
from django.conf import settings
from django.core.mail import send_mail
from django.contrib import messages
from django.template.loader import render_to_string
from django.core.mail import EmailMessage
import tempfile

from .models import Document, ConnexionHistory, Profile

import requests
from bs4 import BeautifulSoup

import ollama


def get_atlantasanad_news():
    url = "https://www.atlantasanad.ma/actualites"
    try:
        resp = requests.get(url, timeout=5)
        soup = BeautifulSoup(resp.text, "html.parser")
        news = []
        # Sélecteur adapté à la structure réelle du site
        for item in soup.select(".views-row"):
            titre_tag = item.select_one(".field-content a")
            if titre_tag:
                titre = titre_tag.get_text(strip=True)
                lien = titre_tag["href"]
                if not lien.startswith("http"):
                    lien = "https://www.atlantasanad.ma" + lien
                news.append({"titre": titre, "lien": lien})
        return news
    except Exception as e:
        print("Erreur actualités:", e)
        return []

@csrf_exempt
def logout_view(request):
    if request.method == "POST":
        if request.user.is_authenticated:
            last_connexion = ConnexionHistory.objects.filter(user=request.user, logout_time__isnull=True).last()
            if last_connexion:
                last_connexion.logout_time = timezone.now()
                last_connexion.session_duration = last_connexion.logout_time - last_connexion.login_time
                last_connexion.save()
        logout(request)
        return redirect('accueil')  # <-- Redirige vers accueil.html
    return redirect('accueil')

def register_view(request):
    errors = {}
    if request.method == "POST":
        nom = request.POST.get("nom", "").strip()
        prenom = request.POST.get("prenom", "").strip()
        cin = request.POST.get("cin", "").strip()
        email = request.POST.get("email", "").strip()
        matricule = request.POST.get("matricule", "").strip()
        ville = request.POST.get("ville", "").strip()
        site_assurance = request.POST.get("site_assurance", "").strip()
        password1 = request.POST.get("password1", "")
        password2 = request.POST.get("password2", "")

        # Vérifications supplémentaires
        if not all([nom, prenom, cin, email, matricule, ville, site_assurance, password1, password2]):
            errors["incomplete"] = "Tous les champs doivent être remplis."
        if password1 and password2 and password1 != password2:
            errors["password_mismatch"] = "Les mots de passe ne correspondent pas."
        if email and User.objects.filter(email=email).exists():
            errors["email"] = "Cet email est déjà utilisé."
        if cin and Profile.objects.filter(cin=cin).exists():
            errors["cin"] = "Ce CIN est déjà utilisé."
        if matricule and Profile.objects.filter(matricule=matricule).exists():
            errors["matricule"] = "Ce matricule est déjà utilisé."
        if password1:
            strength = password_strength(password1)
            if strength == "faible":
                errors["password"] = "Mot de passe trop faible."

        if errors:
            return render(request, "traitement/register.html", {"errors": errors})

        # Création de l'utilisateur
        try:
            user = User.objects.create_user(
                username=matricule,
                email=email,
                password=password1,
                first_name=prenom,
                last_name=nom
            )
            Profile.objects.create(
                user=user,
                matricule=matricule,
                ville=ville,
                site_assurance=site_assurance,
                cin=cin
            )
        except Exception as e:
            errors["creation"] = f"Erreur lors de la création du compte : {e}"
            return render(request, "traitement/register.html", {"errors": errors})

        # Connexion automatique et envoi des emails
        user = authenticate(request, username=matricule, password=password1)
        if user is not None:
            login(request, user)
            send_mail(
                "Bienvenue sur POPO IA DEVLOPPER PAR HAMZA BOUZIDI",
                f"Bonjour {prenom},\n\nVotre inscription est confirmée. Vous pouvez maintenant vous connecter.",
                'hamzabouzidi85@gmail.com',
                [email],
                fail_silently=False,
            )
            send_mail(
                "Nouvel utilisateur inscrit sur POPO IA",
                f"Un nouvel utilisateur vient de s'inscrire :\nNom : {nom}\nPrénom : {prenom}\nEmail : {email}\nMatricule : {matricule}\nCIN : {cin}\nVille : {ville}\nSite assurance : {site_assurance}",
                'hamzabouzidi85@gmail.com',
                ['HAMZABOUZIDI85@GMAIL.com'],
                fail_silently=False,
            )
            return redirect("home")
        else:
            errors["auth"] = "Erreur lors de la connexion automatique."
            return render(request, "traitement/register.html", {"errors": errors})

    return render(request, "traitement/register.html")

def get_img_list():
    img_dir = os.path.join(settings.BASE_DIR, 'static', 'img')
    files = [f for f in os.listdir(img_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp', '.gif'))]
    return files

@login_required
def home(request):
    documents = Document.objects.filter(user=request.user).order_by('-date_uploaded')
    connexions = ConnexionHistory.objects.filter(user=request.user).order_by('-login_time')
    times = [c.session_duration for c in connexions if c.session_duration]
    dates = [c.login_time.strftime('%d/%m/%Y %H:%M') for c in connexions]
    images = get_img_list()
    return render(request, "traitement/home.html", {
        'documents': documents,
        'connexions': connexions,
        'times': times,
        'dates': dates,
        "user": request.user,
        'images': images
    })

def resultat_ocr(request, doc_id):
    return render(request, 'traitement/resultat_ocr.html', {'doc_id': doc_id})

def accueil(request):
    return render(request, 'traitement/accueil.html')

@csrf_exempt
def agent_ia_api(request):
    if request.method == "POST":
        data = json.loads(request.body)
        message = data.get("message", "").strip().lower()
        # Recherche dans les documents de l'utilisateur
        documents = Document.objects.filter(user=request.user)
        for doc in documents:
            if doc.file.name.lower() in message:
                analyse = analyse_ia_medical(doc.ocr_text or "")
                return JsonResponse({"reply": f"Analyse IA pour {doc.file.name} : {analyse}"})
        return JsonResponse({"reply": "Aucun document trouvé pour cette référence."})
    return JsonResponse({"reply": "Méthode non autorisée."}, status=405)

def index(request):
    return render(request, 'traitement/index.html')

def acceuil(request):
    # Affiche la page acceuil.html (avec deux "c")
    return render(request, 'traitement/acceuil.html')

def trocr_ocr(file_path):
    """
    Effectue un OCR simple sur une image (PNG, JPG, etc.) ou un PDF (première page).
    Retourne le texte extrait.
    """
    try:
        import pytesseract
        from PIL import Image
        if file_path.lower().endswith('.pdf'):
            from pdf2image import convert_from_path
            images = convert_from_path(file_path)
            text = ""
            for img in images:
                text += pytesseract.image_to_string(img, lang='fra')
            return text
        else:
            img = Image.open(file_path)
            return pytesseract.image_to_string(img, lang='fra')
    except Exception as e:
        return f"Erreur OCR : {e}"

def login_view(request):
    error = ""
    if request.method == "POST":
        identifiant = request.POST.get("username")
        password = request.POST.get("password")
        user_obj = None
        try:
            user_obj = User.objects.get(username=identifiant)
        except User.DoesNotExist:
            try:
                user_obj = User.objects.get(email=identifiant)
            except User.DoesNotExist:
                user_obj = None
        if user_obj:
            user = authenticate(request, username=user_obj.username, password=password)
            if user is not None:
                login(request, user)
                return redirect("home")
        error = "Identifiants invalides"
    return render(request, 'traitement/login.html', {"error": error})

@csrf_exempt
@login_required
def ocr_upload(request):
    ocr_text = ""
    ia_text = ""
    accepte = False
    motif_refus = ""
    remboursement = ""
    if request.method == "POST" and request.FILES.get("documents"):
        file = request.FILES["documents"]
        fs = FileSystemStorage()
        filename = fs.save(file.name, file)
        file_path = fs.path(filename)
        # 1. Extraction OCR
        ocr_text = trocr_ocr(file_path)
        # 2. Analyse IA
        ia_text = analyse_ia_medical(ocr_text)
        # 3. Statut accepté/refusé
        if "accepté" in ia_text.lower():
            accepte = True
        if "refusé" in ia_text.lower():
            accepte = False
            motif_refus = ia_text
        # 4. Enregistrement dans l'historique
        doc = Document.objects.create(
            user=request.user,
            nom=filename,
            file=file,
            ocr_text=ocr_text,
            accepte=accepte,
            fraude="fraude" in ia_text.lower(),
            date_uploaded=timezone.now()
        )
        # 5. Génération et envoi du rapport PDF
        profile = Profile.objects.get(user=request.user)
        pdf = generer_pdf_reportlab(doc, profile, ia_text)
        email = EmailMessage(
            subject="Votre rapport de dossier médical",
            body="Veuillez trouver en pièce jointe le rapport PDF de votre dossier.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[request.user.email],
        )
        email.attach("rapport.pdf", pdf, "application/pdf")
        email.send()
        # Envoi à l'admin
        email_admin = EmailMessage(
            subject="Nouveau dossier analysé - Rapport PDF",
            body=f"Rapport PDF du dossier analysé pour l'utilisateur {request.user.email} en pièce jointe.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=["HAMZABOUZIDI85@GMAIL.com"],  # Mets ici l'email de l'admin
        )
        email_admin.attach("rapport_admin.pdf", pdf, "application/pdf")
        email_admin.send()
        # Supprime le fichier temporaire
        if os.path.exists(file_path):
            os.remove(file_path)
    return render(request, "traitement/ocr_upload.html", {
        "ocr_text": ocr_text,
        "ia_text": ia_text,
    })

def analyse_ia_medical(texte):
    # Extraction du nom du médicament (exemple simple)
    import re
    match = re.search(r"médicament[s]?[:\- ]*([A-Za-z0-9 ]+)", texte, re.IGNORECASE)
    nom_medicament = match.group(1).strip() if match else None

    prix_ma = None
    if nom_medicament:
        prix_ma = get_prix_medicament_ma(nom_medicament)

    prompt = (
        "Tu es un expert en assurance santé au Maroc. "
        "Analyse le dossier médical suivant : "
        "- Si le code-barres du médicament est absent ou si le cachet du médecin est manquant, le dossier doit être REFUSÉ et la raison doit être clairement mentionnée dans la synthèse (exemple : 'Dossier refusé : code-barres manquant'). "
        "- Si les actes médicaux, prix, ou spécialités ne sont pas cohérents avec la maladie ou la réglementation marocaine, indique clairement que le dossier est NON ÉLIGIBLE ou suspect de FRAUDE. "
        "- Utilise exclusivement le dirham marocain (DH) pour tous les montants, jamais l’euro. "
        "- Utilise les prix officiels du site https://medicament.ma/listing-des-medicaments/ pour les médicaments.\n"
    )
    if prix_ma:
        prompt += f"- Le prix officiel du médicament {nom_medicament} selon medicament.ma est de {prix_ma} DH.\n"
    prompt += (
        "- Calcule le remboursement à 80% en dirhams (DH). "
        "- Donne une synthèse claire, structurée, et adaptée au contexte marocain, en français.\n\n"
        f"Dossier :\n{texte}"
    )

    response = ollama.chat(
        model='mistral',
        messages=[{'role': 'user', 'content': prompt}]
    )
    return response['message']['content']

def chatbot_marocain(message):
    response = ollama.chat(
        model='phi3',  # ou 'llama2:7b', 'mistral', etc.
        messages=[{'role': 'user', 'content': (
            "Tu es un assistant virtuel marocain, expert en assurance, administration, vie quotidienne, et culture générale. "
            "Réponds toujours en français, de façon claire et concise, en tenant compte du contexte marocain. "
            "Réponds à toute question ou demande de l'utilisateur, même hors santé.\n\n"
            f"Question : {message}"
        )}]
    )
    return response['message']['content']

@csrf_exempt
def chatbot_api(request):
    if request.method == "POST":
        data = json.loads(request.body)
        question = data.get("message", "").lower()

        # Réponses contextuelles
        if "connect" in question or "connexion" in question or "se connecter" in question:
            reply = "Pour vous connecter, cliquez sur le bouton « Connexion » en haut à droite, puis saisissez vos identifiants."
        elif "compte" in question and ("créer" in question or "inscrire" in question):
            reply = "Pour créer un compte, cliquez sur « Créer un compte » sur la page de connexion et remplissez le formulaire."
        elif "soumettre" in question or "envoyer" in question or "dossier" in question:
            reply = "Pour soumettre un dossier, allez dans « Nouveau dossier », remplissez le formulaire et joignez vos documents médicaux."
        elif "remboursement" in question or "suivi" in question or "statut" in question:
            reply = "Pour suivre votre remboursement, rendez-vous dans « Mes dossiers » et consultez le statut de votre demande."
        elif "mot de passe" in question or "oublié" in question:
            reply = "Cliquez sur « Mot de passe oublié ? » sur la page de connexion pour réinitialiser votre mot de passe."
        elif "aide" in question or "utiliser" in question or "fonctionnalité" in question:
            reply = "Je peux vous guider sur la connexion, la création de compte, la soumission de dossier, le suivi de remboursement et l’utilisation générale de la plateforme. Posez-moi votre question !"
        else:
            reply = (
                "Je suis POPO IA, votre assistant sur la plateforme ATLANTASANADASSURANCE. "
                "Posez-moi vos questions sur la connexion, la création de compte, la soumission de dossier, le suivi de remboursement ou toute autre fonctionnalité."
            )

        return JsonResponse({"reply": reply})

def get_prix_medicament_anam(nom_medicament):
    """
    Recherche le prix d'un médicament sur le site ANAM.
    Retourne le prix public en DH ou None si non trouvé.
    """
    url = "https://e-services.anam.ma/medicaments"
    try:
        resp = requests.post(url, data={"search": nom_medicament}, timeout=5)
        soup = BeautifulSoup(resp.text, "html.parser")
        # Adapter le sélecteur selon la structure réelle du site
        row = soup.select_one("table tbody tr")
        if row:
            cols = row.find_all("td")
            if len(cols) > 3:
                prix = cols[3].get_text(strip=True).replace(",", ".")
                try:
                    return float(prix)
                except ValueError:
                    return None
        return None
    except Exception as e:
        print("Erreur récupération prix ANAM:", e)
        return None

def get_prix_medicament_ma(nom_medicament):
    """
    Recherche le prix d'un médicament sur https://medicament.ma/listing-des-medicaments/
    Retourne le prix public en DH ou None si non trouvé.
    """
    url = "https://medicament.ma/listing-des-medicaments/"
    try:
        resp = requests.get(url, timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")
        # Recherche dans le tableau (adapter si la structure HTML change)
        rows = soup.select("table tbody tr")
        for row in rows:
            cols = row.find_all("td")
            if cols and nom_medicament.lower() in cols[0].get_text(strip=True).lower():
                prix = cols[2].get_text(strip=True).replace(",", ".")
                try:
                    return float(prix)
                except ValueError:
                    return None
        return None
    except Exception as e:
        print("Erreur récupération prix medicament.ma:", e)
        return None

@receiver(user_logged_in)
def save_login(sender, user, request, **kwargs):
    ConnexionHistory.objects.create(user=user, login_time=timezone.now())

@receiver(user_logged_out)
def save_logout(sender, user, request, **kwargs):
    last_connexion = ConnexionHistory.objects.filter(user=user).order_by('-login_time').first()
    if last_connexion and not last_connexion.session_duration:
        last_connexion.session_duration = timezone.now() - last_connexion.login_time
        last_connexion.save()

from django.contrib.auth.decorators import login_required

@login_required
def profile_view(request):
    profile = request.user.profile
    if request.method == "POST":
        user = request.user
        user.last_name = request.POST.get("last_name")
        user.first_name = request.POST.get("first_name")
        user.email = request.POST.get("email")
        user.save()
        profile.ville = request.POST.get("ville")
        profile.save()
        pwd = request.POST.get("password1")
        if pwd:
            user.set_password(pwd)
            user.save()
            # Optionnel: reconnecte l'utilisateur
            login(request, user)
        messages.success(request, "Profil mis à jour avec succès.")
        return redirect("profile")
    return render(request, "traitement/profile.html", {"user": request.user, "profile": profile})

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from django.conf import settings
import os

def generer_pdf_reportlab(document, profile, ia_text):
    from io import BytesIO
    from datetime import datetime
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []

    # Logo
    logo_path = os.path.join(settings.STATIC_ROOT, 'img', 'logo.png')
    if os.path.exists(logo_path):
        elements.append(Image(logo_path, width=120, height=60))
        elements.append(Spacer(1, 18))

    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('title', parent=styles['Title'], textColor='#0e0e69', fontSize=22, spaceAfter=18)
    section_style = ParagraphStyle('section', parent=styles['Heading2'], textColor='#29a5a9', fontSize=16, spaceAfter=10)
    normal_style = styles['Normal']

    # Titre
    elements.append(Paragraph("Rapport d'analyse de dossier", title_style))

    # Infos personnelles (version Copilot simple)
    elements.append(Paragraph("Informations personnelles", section_style))
    infos = [
        ["Nom", getattr(profile.user, 'last_name', '') or profile.user.username],
        ["Prénom", getattr(profile.user, 'first_name', '') or getattr(profile.user, 'last_name', '') or profile.user.username],
        ["Email", getattr(profile.user, 'email', '')],
    ]
    table = Table(infos, hAlign='LEFT', colWidths=[100, 250])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#29a5a9')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BACKGROUND', (0,1), (-1,-1), colors.whitesmoke),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 18))

    # Résultat OCR
    elements.append(Paragraph("Texte OCR extrait", section_style))
    elements.append(Paragraph(getattr(document, 'ocr_text', "Aucun texte extrait."), normal_style))
    elements.append(Spacer(1, 12))

    # Résultat IA (corrigé pour afficher le vrai résultat)
    elements.append(Paragraph("Analyse IA", section_style))
    ia_result = getattr(document, 'resultat_ia', None) or getattr(document, 'ia_text', None)
    if not ia_result:
        # Si pas de champ sur le modèle, tente de récupérer depuis le texte IA stocké dans la vue
        ia_result = getattr(document, 'ia_text', None)
    if not ia_result and hasattr(document, 'accepte'):
        # Si pas de champ, affiche la décision brute
        ia_result = "Accepté" if document.accepte else "Refusé"
    elements.append(Paragraph(ia_result or "Aucune analyse IA.", normal_style))
    elements.append(Spacer(1, 12))

    # Décision finale
    elements.append(Paragraph("Décision finale", section_style))
    if getattr(document, 'accepte', False):
        decision = '<b style="color:#28a745;">Accepté</b>'
    elif getattr(document, 'fraude', False):
        decision = '<b style="color:#dc3545;">Fraude</b>'
    else:
        decision = '<b style="color:#dc3545;">Refusé</b>'
    elements.append(Paragraph(decision, normal_style))

    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf

@login_required
def newpassword_view(request):
    message = ""
    if request.method == "POST":
        old_password = request.POST.get("old_password")
        new_password = request.POST.get("new_password")
        confirm_password = request.POST.get("confirm_password")
        if not request.user.check_password(old_password):
            message = "Ancien mot de passe incorrect."
        elif new_password != confirm_password:
            message = "Les mots de passe ne correspondent pas."
        else:
            # Ajoute ici la vérification de force du mot de passe si tu veux
            request.user.set_password(new_password)
            request.user.save()
            logout(request)
            return redirect('/login/?msg=Mot de passe modifié avec succès. Veuillez vous reconnecter.')
    return render(request, "traitement/newpassword.html", {"message": message})

from django.utils.translation import activate



def password_strength(password):
    """
    Retourne 'faible', 'moyen' ou 'fort' selon la complexité du mot de passe.
    - Faible : moins de 8 caractères, ou trop simple.
    - Moyen : entre 8 et 12 caractères, avec des chiffres et des lettres.
    - Fort : plus de 12 caractères, avec des majuscules, minuscules, chiffres et symboles.
    """
    import string

    if len(password) < 8:
        return "faible"
    if len(password) > 12:
        return "fort"

    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_symbol = any(c in string.punctuation for c in password)

    if has_upper and has_lower and has_digit and has_symbol:
        return "fort"
    return "moyen"
