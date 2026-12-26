# ADR-0001: Musikinput ohne Spotify-Credentials – Suche über freie APIs + lokale BPM-Analyse

- **Status:** Vorgeschlagen (zur Abstimmung mit dem Nutzer)
- **Datum:** 2026-12-26
- **Betrifft:** Produkt-Entscheidung „Streaming-Dienste" in `AGENTS.md`, Battleplan Phase 1

## Kontext

Die Referenz ballroom-music.net erlaubt Nutzern, nach Liedtitel und Interpret zu suchen
und das Lied direkt aus den Suchergebnissen auszuwählen – ohne Weiterleitung zur
Spotify-Webseite oder -App. Die ursprüngliche Planung (`AGENTS.md`, Battleplan Phase 1)
sah dafür die Spotify Web API im Client-Credentials-Flow vor. Dafür ist eine
Spotify-Developer-App mit Client ID/Secret erforderlich – eine Registrierungs-Hürde,
die der Nutzer vermeiden möchte. Spotify war eine erste Idee, keine bewusste
Pflicht-Entscheidung. Zusätzlich wurde die BPM-Ermittlung bei ballroom-music.net über
eine zweite Webseite abgewickelt, was als störend empfunden wird.

## Problem

Wie nimmt danceFinder Musikinput des Nutzers entgegen (Titel + Interpret, Auswahl der
Version, BPM-Ermittlung), ohne dass Spotify-Developer-Credentials nötig sind und ohne
externe BPM-Zweitwebseite?

## Alternativen

| Alternative | Beschreibung | Bewertung |
|---|---|---|
| **Spotify Client-Credentials** (bisheriger Plan) | Suche + Audio-Features über Spotify Web API | Verworfen: Registrierungs-Hürde (Developer-Dashboard, Client ID/Secret) |
| **Manuelle BPM-Eingabe** | Nutzer tippt BPM + Takt selbst ein | Als Fallback behalten, allein nicht ausreichend (Nutzer kennt BPM oft nicht) |
| **Audio-Upload + lokale Analyse** | Nutzer lädt eigene Audiodatei hoch, BPM-Erkennung via librosa/aubio |Guter Datenschutz, aber höhere Nutzerhürde (Datei vorhanden?) |
| **AcoustID/MusicBrainz-Fingerprinting** | Audio-Fingerabdruck → Song-Erkennung → BPM aus MusicBrainz | BPM-Daten in MusicBrainz lückenhaft; zusätzlicher API-Key nötig |
| **GetSongBPM/SongBPM-API** | Spezialisierte BPM-APIs | Externe Abhängigkeit, Rate-Limits, genau die „zweite Webseite", die vermieden werden soll |
| **Deezer-API allein** | Suche ohne Auth, aber keine BPM-Daten | BPM müsste trotzdem anderweitig ermittelt werden |
| **iTunes/Deezer-Suche + lokale BPM-Analyse** | Suche über freie API, BPM aus 30s-Preview lokal mit librosa | **Gewählt** (siehe Entscheidung) |
| **Tap-Button (BPM-Counter)** | Nutzer tippt im Takt mit, JS berechnet BPM | Nur Ergänzung, nicht als Hauptweg |

## Entscheidung

**Musikinput über freie Such-APIs (iTunes Search API und/oder Deezer API) mit
anschließender lokaler BPM-Analyse der 30-Sekunden-Vorschau.**

Ablauf:
1. Nutzer gibt Titel + Interpret ein.
2. Backend sucht über iTunes Search API (`itunes.apple.com/search?term=...&entity=song`)
   und/oder Deezer API (`api.deezer.com/search?q=...`) – beide ohne Authentifizierung
   nutzbar.
3. Suchergebnisse enthalten verschiedene Versionen des Songs (Original, Acoustic,
   Remix, Live, …), soweit verfügbar. Nutzer wählt seine Version.
4. Backend lädt die 30-Sekunden-Preview-URL herunter und erkennt BPM lokal mit
   `librosa` (`librosa.beat.beat_track`).
5. Taktart: Default 4/4, im UI umschaltbar (3/4, 2/4, …) – automatische Taktart-Erkennung
   ist unzuverlässig und wird nicht angestrebt.
6. BPM + Taktart gehen in die bestehende Tanz-Engine (`POST /api/match`).

**Spotify wird nicht ausgeschlossen, aber entpriocht:** Eine Spotify-Integration kann
später als zusätzliche Quelle ergänzt werden (z. B. für Nutzer, die ihre Spotify-
Bibliothek verknüpfen möchten – OAuth2 + PKCE war ohnehin erst für Phase 3 vorgesehen).

## Konsequenzen

- **Änderung der Produkt-Entscheidung in `AGENTS.md`:** Die Zeile „Streaming-Dienste:
  MVP: nur Spotify (Pflicht)" wird ersetzt durch „Musikinput: Suche über freie APIs
  (iTunes/Deezer) + lokale BPM-Analyse; Spotify optional als spätere Erweiterung".
  Dieser ADR ist die Grundlage für diese Anpassung.
- **Neue Dependencies:** `librosa` (Audio-Analyse), `httpx` (bereits vorhanden für
  API-Calls). `librosa` zieht `numpy`, `scipy`, `soundfile` etc. nach – das Inventar
  wächst spürbar, ist aber etablierte Open-Source-Software.
- **Battleplan Phase 1/2 verschiebt sich:** Die lokale Audio-Analyse (ursprünglich
  Phase 2 mit LLM) wird teilweise vorgezogen – allerdings mit klassischer
  Signalverarbeitung (librosa) statt LLM. Das LLM aus Phase 2 bleibt als
  Verfeinerungs-Option bestehen.
- **Datenschutz:** Die 30s-Previews werden vom Backend geladen und analysiert. Das
  widerspricht nicht der Grundsatz „Keine Audio-Rohdaten verlassen das Gerät", da
  nur Preview-Streams der APIs verarbeitet werden, keine Nutzer-eigenen Dateien.
  Eigene Uploads (Alternative oben) wären ein separater künftiger ADR.
- **Kein Vendor-Lock-in:** Such-APIs sind austauschbar hinter einem Adapter-Interface
  (bestehendes Prinzip „Pro Streaming-Dienst ein Adapter").
- **Rate-Limits:** iTunes/Deezer haben undokumentierte Limits; Caching der
  Suchergebnisse und BPM-Analysen ist vorzusehen.

## Revisions-Kriterien

Dieser ADR wird revisitiert, wenn:
- iTunes/Deezer ihre freien Endpoints ändern oder abschalten,
- die lokale BPM-Erkennung von librosa in der Praxis zu unzuverlässig ist
  (dann: Bewertung von AcoustID oder doch Spotify Audio-Features),
- der Nutzer Spotify-Credentials bereitstellt und die Spotify-Integration
  priorisieren möchte.
