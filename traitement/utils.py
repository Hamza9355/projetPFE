import pytesseract
from PIL import Image
import pdf2image

# Pour Windows : indique le chemin de Tesseract si besoin
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def process_pdf_or_image(file):
    """
    Prend un fichier PDF ou image (jpg, jpeg, png) et retourne le texte extrait par OCR.
    """
    if file.name.lower().endswith('.pdf'):
        try:
            images = pdf2image.convert_from_bytes(file.read())
            return ''.join(pytesseract.image_to_string(img, lang='fra') for img in images)
        except Exception as e:
            return f"Erreur lors du traitement du PDF : {str(e)}"
    elif file.name.lower().endswith(('jpg', 'jpeg', 'png')):
        try:
            image = Image.open(file)
            return pytesseract.image_to_string(image, lang='fra')
        except Exception as e:
            return f"Erreur lors du traitement de l'image : {str(e)}"
    else:
        return "Format de fichier non pris en charge. Veuillez télécharger un fichier PDF ou une image."
