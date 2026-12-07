# A51 - Music Player

Un rave 3D di alieni grigi, da guardare con gli occhiali AR (RayNeo GT Max) collegati all'iPhone. Sfondo nero puro: negli occhiali diventa trasparente e restano solo palco, luci e folla.

**Sito:** https://salvogeraci030899-wq.github.io/area51/ (dopo aver attivato GitHub Pages, vedi sotto)

## Cosa c'è
- Arena a 360° con palco centrale e maxischermo: ci cammini dentro a piedi, in mezzo a circa 260 alieni, e puoi salire sul palco.
- **Base 51** (terza location, tasto Location): l'arena del gioco [Arena 51](https://github.com/salvogeraci030899-wq/Arena51) trasformata in rave. Arena chiusa con muri e strisce al neon che seguono i colori, balconata a 5 m con alieni che ballano anche lassù, due ponti, torri d'angolo, scale, pilastri, quattro maxischermi sui muri, DJ sulla pedana centrale e la nave madre sopra. Vicino alla pedana compare **Gioca ad Arena 51**: si apre il gioco a tutto schermo, la musica va in pausa e con **Torna al rave** riprende tutto da dove eri.
- Folla di alieni animati che reagiscono alla musica (pugni al cielo, braccia alzate, teste che annuiscono), DJ alieno con mixer.
- Teste mobili, wash, coni di luce nel fumo, laser, strobo, fuochi, bloom.
- Musica: demo set techno 128 BPM generato dal codice, oppure carichi un tuo brano.
- Puoi caricare un tuo alieno `.glb` dal menu.
- **Menu del rave a tutto schermo** (tieni premuto sulla scena): solo tasti sospesi, senza pannello. Indietro, play e avanti a sinistra; Break, Laser, DROP, Strobo e Fuochi al centro con i colori sotto; Musica, Microfono, 3D, Balla da solo e Consolle a destra; filtro in basso. Si chiude toccando un punto vuoto, con ✕ o da solo dopo qualche secondo.
- **Barra laterale della musica in orizzontale**: 7 tasti distribuiti in colonna (Brani, Playlist, In coda, Mic, 3D, Impostazioni, Rave).
- **Balli da solo** (dopo qualche secondo senza toccare): resti nel cuore della folla, davanti al palco, né in prima fila né in fondo; ti sposti anche di lato e all'indietro ma lo sguardo resta sempre sul palco, mai su corridoio o tribune. La folla si scosta per farti passare.
- **Sincronia cuffie automatica**: iOS dice quanto ritarda l'uscita audio (AirPods e altre Bluetooth, altoparlante, occhiali) e la grafica aspetta altrettanto, così salti, luci, balli e Thriller arrivano insieme al suono; ritocco a mano in Impostazioni.
- **Guarda col telefono**: col giroscopio, ruotando l'iPhone lo sguardo nel rave gira con lui (qualsiasi impugnatura); tasto nel menu del rave e in Impostazioni.
- **Folla regolabile**: 200, 250 o 300 alieni (Impostazioni → Grafica e batteria); oltre 200 occupano anche i lati del palco, e se il telefono fatica i più lontani spariscono da soli.
- **Show di Thriller**: mentre si esibisce MJ il palco è chiuso, si arriva al massimo in seconda o terza fila (avviso a schermo); chi è sul palco o in consolle viene portato in pista.
- **Microfono**: gli alieni ballano su qualsiasi musica che suona intorno (cassa con Spotify, TV, altro telefono); livello automatico, genere e BPM dal suono. Tasto nel pannello effetti o in Impostazioni → Rave.
- **Rave 3D** (tasto 3D nella barra della musica in orizzontale, o Impostazioni → Occhiali): immagine affiancata, una per occhio (Half SBS), con profondità regolabile. Anche musica, impostazioni, menu, avvisi e pannello effetti vengono disegnati per entrambi gli occhi, e il telefono diventa un touchpad: appoggi il dito, negli occhiali compare un cerchio, lo porti sul tasto e sollevi per premere; scorrimento veloce per le liste, cerchio fermo su una barra per trascinarla. Sugli occhiali va attivata la modalità 3D.
- Funziona offline dopo la prima apertura (service worker): conviene aprirlo la prima volta sotto Wi-Fi, scarica circa 22 MB.

## Comandi
| Controller | Tastiera | Azione |
|---|---|---|
| Pollice sinistro | – | Joystick: cammina, fino in fondo corri |
| Pollice destro | – | Trascina per guardarti intorno, doppio tocco fuochi |
| Stick sinistro | WASD | Cammina |
| Stick destro | Frecce | Guarda |
| A | Spazio | Fuochi |
| X | C | Play e pausa |
| Y | P | Cambia colori |
| Start | M | Menu |
| B | Esc | Nascondi / mostra menu |

Touch: trascina per guardare, doppio tocco per i fuochi.

## Attivare GitHub Pages
Settings → Pages → Source: **GitHub Actions**. Il workflow in `.github/workflows/pages.yml` pubblica il sito a ogni push su `main`.

## Struttura
- `index.html` — tutta l'app (three.js 0.160 da jsDelivr, nessun build).
- `assets/` — modelli 3D `.glb` (texture ridotte a 1K per l'iPhone).
- `sw.js`, `manifest.webmanifest`, `icon.png` — installazione sulla schermata Home e uso offline.

## Crediti dei modelli 3D
Tutti da Sketchfab, licenza [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Le texture sono state ridimensionate e ricompresse.

Icona: alieno che twerka creato dall'autore del progetto con Gemini di Google (i termini di Google lasciano a chi lo genera la proprietà e l'uso, anche commerciale).

L'elenco vero è `PACK` in `index.html` (file, dimensioni, misura e crediti): l'app genera da lì i crediti. Strumenti per cambiare i modelli in `tools/`. Per la versione da pubblicare: `FEAT={mj:false,brandDJ:false}`.

| Modello | Autore | File |
|---|---|---|
| Billions stars Skybox HDRI panorama (cielo stellato) | Aliaksandr.melas | `assets/sky.jpg` |
| [Alien Walk](https://sketchfab.com/3d-models/alien-walk-f339a62af93d406caa64aad1c7851838) | ShaxerTakkuY | `assets/alien.glb` |
| [Grey Alien idle](https://sketchfab.com/3d-models/grey-alien-idle-4983ac47fa674c1e8e9230c8afa4546e) | ShaxerTakkuY | `assets/idle.glb` |
| [Alien Rumba Dancing](https://sketchfab.com/3d-models/alien-rumba-dancing-c39492fc2244469eb186bede9a8b0006) | renatosg182 | `assets/rumba.glb` |
| [Metaverse Concert Stage](https://sketchfab.com/3d-models/metaverse-concert-stage-3583441471d94ff0a353752d3c036be2) | AGUNG.IHACKSTUFF | `assets/stage.glb` |
| [UFO](https://sketchfab.com/3d-models/ufo-75655f43c4fc4c56ab60746caf7119fe) | sebslom | `assets/ufo.glb` |
| [Pioneer DDJ-SB3](https://sketchfab.com/3d-models/pioneer-ddj-sb3-ade0c945b1cd42f39463e0168d2dea5f) | Howie Duhzit | `assets/ddj.glb` |
| [Michael Jackson (Thriller)](https://sketchfab.com/3d-models/michael-jackson-thriller-5747d705aeaf4c6fa3b3c50d01906ab8) | MrLOCKiDY | `assets/mj.glb` (tassellato, riggato, texture migliorata) |
| [Line Array](https://sketchfab.com/3d-models/line-array-cc558455c6d141ccb69c23222af46c8a) | Wilmer Jose Saumeth Suarez | `assets/linearray.glb` |
| [Moving Head Beam (low Poly)](https://sketchfab.com/3d-models/moving-head-beam-low-poly-51c5372660b44a508cb8a273203da0d9) | Lord Henry | `assets/beam.glb` |
| [Low Poly Wash Moving Head](https://sketchfab.com/3d-models/low-poly-wash-moving-head-0c87b5fe159f42be8af7c0f0a5b714dd) | CN Entertainment | `assets/wash.glb` |
| [Eroded Desert Rock](https://sketchfab.com/3d-models/eroded-desert-rock-b6f6b255971d4b91bb708e406671535a) | bilgehan.korkmaz | `assets/rock.glb` |

## Consolle DJ e music player
- Il DJ suona davvero il demo set: apre il filtro nell'intro, gira la manopola nel crescendo, alza le braccia sul drop e batte sugli stab.
- Sali sul palco e mettiti dietro la consolle: compare **Prendi la consolle**. Il DJ si sposta di lato e si apre il player.
- Player: libreria salvata sul telefono (IndexedDB), import multiplo dall'app File, link diretti a MP3/stream, playlist, coda, casuale, ripeti, controlli dalla schermata di blocco.
- Effetti dal vivo: filtro (passa-basso a sinistra, passa-alto a destra), volume, DROP, BREAK, LASER, STROBO, FUOCHI. La folla reagisce.
- Controller in consolle: A conferma, X play/pausa, Y drop, B chiude il pannello, frecce/stick per muoverti tra i comandi.
- Quando lasci la consolle il DJ continua con la tua musica (la coda riparte da capo alla fine).
- Se non tocchi niente per qualche secondo il tuo personaggio va a ballare da solo: cammina tra la folla, si ferma, balla e salta sui drop.
- Spotify e Apple Music non permettono di prendere il loro audio: si usano file audio propri.

## Balli e generi
- 30 animazioni di ballo Mixamo e 2 pose convertite in `assets/dances.glb` (contenitore GLB, quaternioni a 30 fps), con `tools/dances_add.py` per aggiungerne altre: house, shuffle, running man, robot, hip hop (5 varianti), uprock, b-boy, flair, headspin, samba (2), rumba, twerk, swing, twist, moonwalk, Thriller 1-4 e altre. Sul drop una parte della folla si ferma in posa.
- L'app riconosce il genere dall'audio (BPM, cassa dritta, energia): techno e house, hip hop, latino e reggaeton, pop e funk, lento. Ogni gruppo di alieni sceglie un ballo di quel genere, lo cambia ogni 6-16 secondi e lo adatta ai BPM.
- Per ogni brano si può fissare lo stile dal menu del brano, alla voce Stile di ballo.

## Easter egg
Se il nome del brano o del file contiene "thriller", tutta la folla esegue all'unisono la coreografia completa (Mixamo Thriller 1-4), legata al punto del brano: pausa, avanti e indietro restano in sincronia. Il DJ lascia la consolle, cammina al centro del palco e balla rivolto alla folla; a fine brano torna al suo posto. Le mosse di Thriller non compaiono con nessun'altra musica.

## In background e in verticale
- La musica continua con lo schermo bloccato o con un'altra app aperta: quando esci passa a un lettore diretto (il demo set viene registrato in un file audio al primo ascolto) e quando rientri torna al lettore con effetti, nello stesso punto. Controlli dalla schermata di blocco.
- In verticale si apre Area 51 Music in formato iPhone: lista, mini player, barra delle schede; toccando il mini player si apre In riproduzione a tutto schermo con deck e colori. In orizzontale torna il rave.

## Piedi a terra
- Ogni scheletro misura a ogni fotogramma la posizione reale di caviglie e punte (con l'altezza della suola presa dalla mesh) e si abbassa o alza perché il piede più basso tocchi il pavimento, con qualsiasi ballo.
- La folla sta solo dove il pavimento è piano sotto i piedi (dislivello sotto 2,5 cm), senza ostacoli entro 30 cm, davanti e ai lati del palco: niente alieni dietro il palco, su gradini o bordi.

## Niente menu
- In verticale: Area 51 Music. In orizzontale: se non suona niente sei alla consolle con l'app aperta; se la musica va già, sei direttamente nel rave.
- Start o B sul controller aprono e chiudono la musica.
- Leggerezza: massimo 60 fotogrammi al secondo, risoluzione massima 1,75x adattiva, scena a un terzo dei fotogrammi dietro l'app aperta, foschia con meno strati.

## Tag dei brani
- Titolo, artista, album, anno e copertina letti da MP3 (ID3 v2.2/2.3/2.4) e M4A/AAC (atomi MP4), senza librerie esterne.
- La copertina (ridotta a 320 px) compare in lista, In riproduzione con lo spettro sopra, mini player, schermata di blocco e sullo schermo LED del palco.
- La ricerca trova anche artista e album. I brani già importati vengono letti in sottofondo.

## Mix automatico e ordinamento
- Due piatti con effetti: negli ultimi secondi di un brano il successivo entra in dissolvenza (4, 6 o 10 s, oppure spento) dalla scheda In coda.
- Libreria ordinabile per aggiunti di recente, titolo, artista (poi album) o durata; la scelta resta salvata.
