from django import forms
from .models import Document
class UploadFileForm(forms.Form):
    file = forms.FileField(
        label='Choisir un fichier PDF ou image',
        required=True,
        widget=forms.ClearableFileInput(attrs={
            'accept': 'application/pdf,image/*'
        })
    )

class DocumentOCRForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = '__all__'

class CustomLoginForm(forms.Form):
    identifier = forms.CharField(
        label="Matricule ou e-mail",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Matricule ou e-mail",
            "style": "border-radius:16px;font-size:1.1rem;padding:14px;"
        })
    )
    password = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Mot de passe",
            "style": "border-radius:16px;font-size:1.1rem;padding:14px;"
        })
    )

class MultiUploadForm(forms.Form):
    files = forms.FileField(
        widget=forms.ClearableFileInput(attrs={'multiple': True, 'accept': 'application/pdf,image/*'}),
        label="Déposer vos documents médicaux (images, PDF, radios, etc.)"
    )
