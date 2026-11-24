import datetime

def analyser_dossier(fichier):
    """
    Simule l’analyse d’un dossier médical à partir d’un fichier.
    Cette fonction peut être remplacée plus tard par une vraie analyse OCR.
    
    :param fichier: fichier PDF/image téléchargé par l’utilisateur
    :return: dictionnaire avec les données extraites
    """
    # Simulation des résultats extraits
    nom = "Hamza Bouzidi"
    montant = "1 200 MAD"
    type_soins = "Consultation médicale"
    date = datetime.date.today().strftime('%d/%m/%Y')
    valide = True

    return {
        'nom': nom,
        'montant': montant,
        'type_soins': type_soins,
        'date': date,
        'valide': valide
    }
