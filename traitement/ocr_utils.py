# traitement/ocr_utils.py

import pytesseract
from PIL import Image
import fitz  # PyMuPDF
import io

def process_ocr(fichier):
    extension = fichier.name.split('.')[-1].lower()

    if extension in ['jpg', 'jpeg', 'png']:
        image = Image.open(fichier)
        texte = pytesseract.image_to_string(image, lang='eng+fra')
    elif extension == 'pdf':
        texte = ""
        pdf = fitz.open(stream=fichier.read(), filetype='pdf')
        for page in pdf:
            pix = page.get_pixmap()
            img_data = pix.tobytes("png")
            image = Image.open(io.BytesIO(img_data))
            texte += pytesseract.image_to_string(image, lang='eng+fra')
    else:
        texte = "Format non supporté"
    
    return texte
