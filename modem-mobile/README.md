# MODEM Maroc — client Expo Go

## Préparation

1. Installer **Expo Go** sur l’iPhone depuis l’App Store.
2. Se connecter au même compte Expo sur l’iPhone (Expo Go) et le PC
   (`npx expo login` dans PowerShell).
3. Connecter l’iPhone et l’ordinateur au même Wi-Fi.
4. Vérifier `EXPO_PUBLIC_SITE_URL` dans `.env`. L’adresse doit être celle du
   PC sur le réseau local, jamais `localhost` ou `127.0.0.1`.
5. Depuis la racine du dépôt, démarrer Django dans un premier terminal :

   ```powershell
   .\venv\Scripts\python.exe manage.py runserver 0.0.0.0:8000
   ```

6. Dans un second terminal, démarrer Expo :

   ```powershell
   Set-Location modem-mobile
   npm start -- --lan
   ```

7. Scanner le QR affiché dans le terminal avec l’appareil photo ou le scanner
   intégré à Expo Go.

L’application montre le site servi par Django : les deux serveurs doivent
rester démarrés. Ce PC indique le réseau Wi-Fi comme « Public » dans Windows ;
si vous faites confiance à ce réseau, passez-le au profil « Privé » et
autorisez Python et Node.js dans le pare-feu privé. N’ouvrez pas ces ports sur
un Wi-Fi public.

Copier `.env.example` vers `.env` et remplacer `localhost` par l’adresse IPv4
Wi-Fi actuelle du PC (affichée par `ipconfig`). Autoriser également cette
adresse dans `DJANGO_ALLOWED_HOSTS` pour Django. Les adresses Wi-Fi peuvent
changer après un redémarrage du routeur.
