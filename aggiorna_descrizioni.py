"""Aggiunge il link di iscrizione alle descrizioni dei video di @NZNTH.

Anteprima (non modifica nulla):  python aggiorna_descrizioni.py
Modifica reale:                  python aggiorna_descrizioni.py --applica
"""
import argparse
import json
import time

HANDLE = "@NZNTH"
LINK = f"https://www.youtube.com/{HANDLE}?sub_confirmation=1"
TESTO = f"▶ Iscriviti al canale: {LINK}"
SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]
MAX_BYTE = 5000  # limite YouTube per la descrizione
CAMPI = ("title", "categoryId", "tags", "defaultLanguage", "defaultAudioLanguage")


def nuova_descrizione(vecchia):
    """Restituisce la descrizione aggiornata, o None se il link c'è già."""
    if LINK.lower() in vecchia.lower():
        return None
    return f"{vecchia.rstrip()}\n\n{TESTO}".strip()


def elenco_video(yt, playlist):
    token = None
    while True:
        pagina = yt.playlistItems().list(
            part="contentDetails", playlistId=playlist, maxResults=50, pageToken=token
        ).execute()
        ids = [v["contentDetails"]["videoId"] for v in pagina["items"]]
        if ids:
            yield from yt.videos().list(part="snippet", id=",".join(ids)).execute()["items"]
        token = pagina.get("nextPageToken")
        if not token:
            return


def esegui(yt, applica=False, limite=150):
    canali = yt.channels().list(part="snippet,contentDetails", mine=True).execute().get("items", [])
    if not canali:
        raise SystemExit("Nessun canale YouTube su questo account.")
    canale = canali[0]
    trovato = canale["snippet"].get("customUrl", "")
    if trovato.lower() != HANDLE.lower():
        raise SystemExit(f"Hai effettuato l'accesso a {trovato or 'un altro canale'}, non a {HANDLE}. "
                         "Elimina token.json e riprova.")

    da_fare = []
    for v in elenco_video(yt, canale["contentDetails"]["relatedPlaylists"]["uploads"]):
        s = v["snippet"]
        testo = nuova_descrizione(s.get("description", ""))
        if testo is None:
            continue
        if len(testo.encode("utf-8")) > MAX_BYTE:
            print(f"SALTATO (descrizione troppo lunga): {s['title']}")
            continue
        da_fare.append((v["id"], s, testo))
    print(f"Video da aggiornare: {len(da_fare)}")
    da_fare = da_fare[:limite]

    if applica and da_fare:
        backup = f"backup_{time.strftime('%Y%m%d_%H%M%S')}.json"
        with open(backup, "w", encoding="utf-8") as f:
            json.dump({i: s for i, s, _ in da_fare}, f, ensure_ascii=False, indent=2)
        print(f"Copia dei dati originali: {backup}")

    for video_id, s, testo in da_fare:
        if applica:
            # i campi non inviati verrebbero cancellati da YouTube
            snippet = {c: s[c] for c in CAMPI if c in s}
            snippet["description"] = testo
            yt.videos().update(part="snippet", body={"id": video_id, "snippet": snippet}).execute()
        print(("AGGIORNATO: " if applica else "ANTEPRIMA: ") + s["title"])
    if not applica:
        print("Nessuna modifica fatta. Aggiungi --applica per procedere.")


def accesso():
    import os
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    cred = Credentials.from_authorized_user_file("token.json", SCOPES) if os.path.exists("token.json") else None
    if cred and cred.expired and cred.refresh_token:
        cred.refresh(Request())
    if not cred or not cred.valid:
        cred = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES).run_local_server(port=0)
    with open("token.json", "w") as f:
        f.write(cred.to_json())
    return build("youtube", "v3", credentials=cred)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--applica", action="store_true", help="modifica davvero i video")
    p.add_argument("--limite", type=int, default=150, help="massimo video per esecuzione")
    a = p.parse_args()
    esegui(accesso(), a.applica, a.limite)
