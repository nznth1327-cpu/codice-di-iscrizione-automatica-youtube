# Inviti all'iscrizione per il canale YouTube @NZNTH

Banner, grafiche e script che invitano a iscriversi al canale. L'iscrizione va sempre confermata dall'utente: nessuno di questi file iscrive qualcuno in automatico.

Link di iscrizione:

```
https://www.youtube.com/@NZNTH?sub_confirmation=1
```

Da computer apre la finestra di conferma; nell'app mobile spesso apre solo il canale.

## File

| File | A cosa serve |
|---|---|
| `banner-sito.html` | Banner con pulsante "Iscriviti" per il sito |
| `filigrana-150x150.png` | Filigrana per tutti i video |
| `schermata-finale-1920x1080.png` | Sfondo per la schermata finale |
| `aggiorna_descrizioni.py` | Aggiunge il link ai video già pubblicati |

## Sito

Copia tutto il contenuto di `banner-sito.html` e incollalo nella pagina prima di `</body>`. Se il visitatore chiude il banner, non ricompare su quel browser.

## Video

In [YouTube Studio](https://studio.youtube.com), da computer:

1. **Filigrana:** in **Personalizzazione > Filigrana video** carica `filigrana-150x150.png`, scegli **Intero video** e pubblica.
2. **Nuovi video:** in **Impostazioni > Impostazioni predefinite caricamento** aggiungi alla descrizione:
   ```
   ▶ Iscriviti al canale: https://www.youtube.com/@NZNTH?sub_confirmation=1
   ```
3. **Schermata finale:** durante il montaggio metti `schermata-finale-1920x1080.png` negli ultimi 5-20 secondi. Il video deve durare almeno 25 secondi. Dopo il caricamento apri **Editor > Schermata finale** e posiziona "Iscriviti" sul cerchio e un video sul rettangolo.

## Video già pubblicati

`aggiorna_descrizioni.py` aggiunge il link in fondo alle descrizioni che non lo contengono. Finora è stato provato solo con dati simulati: controlla l'anteprima e comincia da un solo video.

### Preparazione (una volta sola)

1. Installa Python 3.
2. In [Google Cloud Console](https://console.cloud.google.com) crea un progetto e attiva **YouTube Data API v3**.
3. Configura la schermata di consenso e aggiungi il tuo account come utente di test.
4. Crea un **ID client OAuth** di tipo **App desktop**, scarica il file e salvalo in questa cartella come `client_secret.json`.
5. Installa le librerie:
   ```
   pip install google-api-python-client google-auth-oauthlib
   ```

### Uso

```
python aggiorna_descrizioni.py                        # anteprima, non modifica nulla
python aggiorna_descrizioni.py --applica --limite 1   # prova su un solo video
python aggiorna_descrizioni.py --applica              # aggiorna fino a 150 video
```

Al primo avvio si apre il browser per l'accesso: scegli il canale @NZNTH.

- Prima di ogni modifica i dati originali vengono salvati in un file `backup_*.json`. Il ripristino è manuale.
- Il limite di 150 video serve a restare nella quota giornaliera di YouTube. Se ne hai di più, rilancia lo script il giorno dopo.
- I video la cui descrizione supererebbe 5000 byte vengono saltati e segnalati.

### Problemi comuni

- **"Hai effettuato l'accesso a ... non a @NZNTH":** elimina `token.json` e riprova con l'account giusto.
- **Accesso scaduto o revocato (`invalid_grant`):** elimina `token.json` e ripeti l'accesso.
- **`quotaExceeded`:** la quota giornaliera è finita; riprova il giorno dopo.

## Sicurezza

Non condividere `client_secret.json` e `token.json`: danno accesso al canale. Il `.gitignore` li esclude già dal repository.
