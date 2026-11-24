TARIFS_ACTES = {
    "consultation": 150,
    "radio": 200,
    "irm": 1200,
    "scanner": 900,
    "bilan sanguin": 300,
    "paracétamol": 30,
    "amoxicilline": 80,
    # ... ajoute d'autres actes/médicaments
}

REMBOURSEMENT = {
    "consultation": 0.8,
    "radio": 0.8,
    "irm": 0.8,
    "scanner": 0.8,
    "bilan sanguin": 0.8,
    "paracétamol": 0.8,
    "amoxicilline": 0.8,
    # ...
}

SPECIALITES_AUTORISEES = {
    "irm": ["radiologue", "neurologue"],
    "scanner": ["radiologue", "neurologue"],
    "consultation": ["généraliste", "spécialiste"],
    # ...
}