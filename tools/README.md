# Strumenti per il pacchetto grafico

Servono quando si cambia un modello 3D (vedi `PACK` e `FEAT` in `index.html`).

| Script | A cosa serve |
|---|---|
| `shrink.py` | Riduce le texture dentro un `.glb` (lato massimo e qualità JPEG) per tenere leggero il pacchetto. |
| `walkmap.py` | Rigenera la mappa calpestabile dell'arena (altezza del suolo e ostacoli) da `stage.min.glb`; il risultato va incollato in `WALK` dentro `index.html`. |
| `render.py`, `view.py` | Lettura dei triangoli di un `.glb` e anteprime, usati da `walkmap.py`. |
| `mj/build.py` | Rifinitura del modello dell'easter egg Thriller (tassellatura, scheletro, pesi, texture). Solo versione personale. |

## Versione da pubblicare
In `index.html`, `FEAT={mj:false,brandDJ:false}`: niente easter egg con personaggio reale e consolle generica al posto di quella di marca. I crediti nell'app si aggiornano da soli dal `PACK`.
