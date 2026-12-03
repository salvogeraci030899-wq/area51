# A51 - Music Player · app iOS

La PWA diventa un'app nativa con Capacitor 9. Si compila nel cloud con GitHub Actions, quindi non serve un Mac.

## Perché l'app nativa
Safari può solo **duplicare** lo schermo dell'iPhone. In 3D gli occhiali chiedono 3840×1080, così lo schermo del telefono finisce al centro e ogni occhio ne vede solo una parte: il risultato è uno schermo piccolo.
L'app nativa invece apre gli occhiali come **secondo schermo**:
- sugli occhiali gira una pagina con il solo rave (`index.html?glasses=1`). In 3D la pagina disegna mezza larghezza e il codice nativo la allarga ×2, così ogni occhio riempie il suo pannello da 1920×1080;
- il telefono diventa un touchpad nero e manda agli occhiali tocchi e rotazione (giroscopio);
- libreria, impostazioni e posizione nel brano sono condivise tra le due pagine (stessa origine `capacitor://localhost`);
- quando scolleghi gli occhiali torna l'app di sempre, con la musica in pausa nel punto giusto.

## File
- `build-web.mjs`: copia l'app in `www/`, con three.js e il font Outfit in locale (l'app funziona anche offline)
- `ios-src/AppDelegate.swift`: scena per lo schermo degli occhiali, pagina degli occhiali, plugin `A51Glasses`
- `ios-src/CapacitorView.swift`: registra il plugin nella pagina del telefono
- `setup-ios.sh`: dopo `cap add ios` aggiunge codice nativo, permessi (microfono, movimento), nome e icona
- `testflight.sh`: firma l'app e la invia a TestFlight
- `../.github/workflows/ios.yml`: compila a ogni push. Se ci sono i secret, invia anche a TestFlight

## Per installarla sull'iPhone (una volta sola, tutto dal browser)
1. Iscriviti all'**Apple Developer Program** (99 €/anno).
2. Su developer.apple.com, alla voce Identifiers, registra il Bundle ID `it.a51.musicplayer`.
3. Su App Store Connect crea l'app con quel Bundle ID.
4. In App Store Connect, alla voce Utenti e accessi → Integrazioni → Chiavi API, crea una chiave con ruolo **Admin** e scarica il file `.p8`.
5. Nel repository GitHub, in Settings → Secrets and variables → Actions, aggiungi:
   - `ASC_KEY_ID`: l'ID della chiave
   - `ASC_ISSUER_ID`: l'Issuer ID
   - `ASC_KEY_P8`: il contenuto del file `.p8`
   - `TEAM_ID`: il Team ID (si trova in developer.apple.com → Membership)
6. Avvia di nuovo il workflow "App iOS". La build arriva in **TestFlight** sull'iPhone.

## Versione per lo store
In `index.html` imposta `FEAT={mj:false,brandDJ:false}` (niente MJ, niente consolle con il marchio) e sostituisci i modelli 3D.
