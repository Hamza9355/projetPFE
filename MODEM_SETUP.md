# MODEM — démarrage et gestion du site

## Lancer le site en local

Depuis la racine du dépôt, dans PowerShell :

```powershell
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py createsuperuser
.\venv\Scripts\python.exe manage.py runserver
```

Le site public est disponible sur `http://127.0.0.1:8000/`. Les demandes
d’adhésion, rendez-vous, articles et annonces sont consultables depuis
`http://127.0.0.1:8000/admin/`.

## Lancer l’application sur iPhone avec Expo Go

L’application compagnon se trouve dans `modem-mobile/` et affiche le site MODEM
avec une navigation mobile adaptée. Installer **Expo Go** depuis l’App Store,
puis se connecter **au même compte Expo dans Expo Go et la CLI**
(`npx expo login` dans PowerShell). Connecter ensuite le téléphone et le PC au
même réseau Wi-Fi. Depuis la racine du dépôt, ouvrir deux terminaux PowerShell :

**Terminal 1 — site web Django accessible sur le réseau local :**

```powershell
.\venv\Scripts\python.exe manage.py runserver 0.0.0.0:8000
```

Le téléphone et le PC doivent utiliser le même réseau Wi-Fi. L’adresse locale
de ce PC peut changer : vérifier l’IPv4 avec `ipconfig`. Mettre à jour
`EXPO_PUBLIC_SITE_URL` dans `modem-mobile/.env` et `DJANGO_ALLOWED_HOSTS` dans
l’environnement avant de redémarrer les serveurs.
Le réseau Wi-Fi du PC est actuellement classé « Public » par Windows. Les
connexions locales des deux serveurs peuvent donc être bloquées : si ce Wi-Fi
est un réseau privé de confiance, le définir comme réseau « Privé », puis
autoriser Python et Node.js pour les réseaux privés dans le pare-feu Windows.
Ne pas ouvrir ces ports sur un réseau public.

**Terminal 2 — client Expo :**

```powershell
Set-Location modem-mobile
npm start -- --lan
```

Scanner le QR code du terminal avec **Expo Go**. Garder les deux serveurs en
marche pendant la session. Cette version est un client Expo Go de développement
qui charge le site du PC ; pour l’utiliser hors de ce Wi-Fi ou distribuer une
application iPhone indépendante, il faudra publier le site sous HTTPS et
préparer une application installable signée.

## Importer automatiquement la veille économique

Le projet fournit la commande :

```powershell
.\venv\Scripts\python.exe manage.py import_modem_news
```

Elle importe les titres, extraits courts et liens vers les articles des flux
RSS de Medias24 et Challenge, puis actualise les entrées déjà importées. Les
articles restent attribués à leur média d’origine. Les rubriques et mots-clés
permettent de limiter le fil aux sujets liés aux entreprises et à l’économie ;
la pertinence peut être ajustée dans l’administration. Un flux illisible est
signalé ; si aucun flux ne répond, la commande échoue explicitement.

Pour une veille quotidienne, créer une tâche dans le **Planificateur de tâches
Windows** : déclencheur quotidien, programme
`C:\Users\HP\monprojet\venv\Scripts\python.exe`, arguments
`manage.py import_modem_news` et dossier de démarrage
`C:\Users\HP\monprojet`. Adapter ces chemins si le dépôt est déplacé.

Pour modifier les flux, définir la variable d’environnement
`MODEM_NEWS_FEEDS` au format `Média|URL,Média|URL`, par exemple :

```text
Medias24|https://medias24.com/feed/,Challenge|https://www.challenge.ma/feed/
```

## Adhésions, rendez-vous et annonces B2B

- Les demandes d’adhésion créent un compte, un profil membre et, si demandé, un
  rendez-vous. La cotisation reste en attente jusqu’à validation par MODEM.
- Dans l’administration, un gestionnaire peut confirmer un rendez-vous, mettre
  à jour le statut de cotisation et relire les annonces B2B avant de les
  publier. La publication est réservée aux adhérents marqués « Réglé ».
- Les créneaux réservés ne sont pas proposés pour la même date ; le serveur
  vérifie aussi la disponibilité au moment de l’enregistrement.

## Paiement et réseaux sociaux

Aucun prestataire, compte marchand ou lien de paiement n’ayant été fourni, le
site ne collecte pas de coordonnées bancaires et ne prétend pas effectuer de
paiement. Après avoir choisi et configuré un prestataire, définir
`MODEM_PAYMENT_URL` dans l’environnement du serveur pour afficher son lien de
paiement sécurisé dans l’espace adhérent. La confirmation réelle du paiement
doit être reliée au prestataire avant de marquer une cotisation comme réglée.

Les liens sociaux actuels ouvrent des recherches MODEM sur Facebook, YouTube et
LinkedIn. Les remplacer par les URL officielles dès qu’elles sont disponibles.

Le site comprend également une PWA installable depuis le navigateur (option
« Ajouter à l’écran d’accueil »).
