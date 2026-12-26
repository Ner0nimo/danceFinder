# Battleplan – Dance-Finder

Umsetzungsplan für den Dance-Finder (PWA + FastAPI, Spotify-Integration, lokales LLM in Phase 2).
Entscheidungen sind in AGENTS.md dokumentiert.

## Vision

„Welchen Tanz tanze ich zu diesem Song?" – beantwortet zuverlässig, offline-freundlich und datensparsam.
Referenz: ballroom-music.net/dance-finder (funktioniert für den Nutzer nicht mehr zuverlässig).

## Phasen-Übersicht

| Phase | Ziel | Kern-Features |
|---|---|---|
| 0 | Fundament | Repo-Setup, Spotify-App-Registrierung, Projektgerüst |
| 1 | MVP | Spotify-Suche, Tanz-Zuordnung, PWA-Grundgerüst |
| 2 | Audio-KI | Lokales Audio-LLM für Takt/Tanz, BPM-Verfeinerung |
| 3 | Ausbau | Weitere Streaming-Dienste, Komfort-Features, Community-Daten |

---

## Phase 0 – Fundament (Woche 1)

- [ ] Spotify Developer App registrieren (https://developer.spotify.com/dashboard), Client ID/Secret als Env-Vars (`.env`) – Client-Credentials-Flow, keine Redirect-URI nötig
- [ ] Projektgerüst: `backend/` (FastAPI, Uvicorn, Pydantic), `frontend/` (statisches PWA-Gerüst), `shared/dance_styles/`, `tests/`
- [ ] Dev-Setup: `.env.example`, `docker-compose` optional, Makefile/Task-Runner für Start/Tests
- [ ] Erste Tanzstil-Daten: Liste der Standardtänze (Walzer, Tango, Foxtrott, Quickstep, Cha-Cha, Rumba, Jive, Samba, Salsa, Bachata u. a.) mit typischen BPM-Bereichen und Taktarten in `shared/dance_styles/`
- [ ] CI-Grundgerüst (Lint + Tests)

**Abnahmekriterium:** Backend startet lokal, `/health` antwortet, Frontend wird ausgeliefert.

## Phase 1 – MVP (Woche 2–4)

- [x] Tanz-Engine: regelbasierte Zuordnung BPM + Takt → Tanzstil(e) inkl. Konfidenz/Toleranz; Regeln kommen aus `shared/dance_styles/` (datengetrieben, testbar) — **erledigt in PR #2**
- [ ] Musikinput gemäß [ADR-0001](adr/0001-music-input-ohne-spotify.md): Suche nach Titel/Interpret über **freie APIs** (iTunes Search und/oder Deezer, ohne Credentials)
- [ ] Versionsauswahl: Suchergebnisse zeigen verschiedene Versionen (Original, Acoustic, Remix, …) zur Auswahl
- [ ] BPM-Ermittlung: 30s-Preview herunterladen und **lokal mit librosa analysieren** (keine externe BPM-Webseite)
- [ ] Taktart: Default 4/4, im UI umschaltbar
- [ ] PWA: Manifest, Service Worker (Offline-Cache für App-Shell), installierbar, mobil optimiert — **Grundgerüst erledigt in PR #1**
- [ ] UI: Suchfeld → Ergebnisliste → Versionsauswahl → Detailkarte „Tanz: X (BPM y, Takt z, Konfidenz)"
- [ ] Tests: Unit-Tests für Zuordnungslogik (Grenzfälle BPM, ungewöhnliche Takte) — **erledigt in PR #2**; API-Mocks für Musik-APIs

**Abnahmekriterium:** Nutzer kann nach Titel + Interpret suchen, eine Version auswählen und bekommt eine begründete Tanz-Zuordnung – als installierbare PWA, ohne Spotify-Credentials.

## Phase 2 – Lokales Audio-LLM (Woche 5–9)

- [ ] Recherche & Auswahl: kleines lokales Audio-Modell (~1–3B Parameter) – Kandidaten: whisper.cpp (Speech, aber robust lokal), spezialisierte Beat/Tempo-Modelle via ONNX/llama.cpp; ollama als Runtime-Option
- [ ] Internes LLM-Interface im Backend (`analyze_audio(file) -> {bpm, time_signature, dance_style_hint}`), austauschbar
- [ ] Upload von Audio-Dateien (lokal, kein Cloud-Upload) zur Verfeinerung von BPM/Takt
- [ ] Fusion: Spotify-Features + LLM-Ergebnis → kombinierte Empfehlung mit Konfidenz
- [ ] Performance: Modell läuft auf üblicher Laptop-Hardware (CPU, evtl. GPU optional); Ladezeiten < akzeptabel
- [ ] Tests: synthetische Audio-Samples verschiedener Tänze, Genauigkeit messen

**Abnahmekriterium:** Lokale Audio-Datei eines Songs wird analysiert, Takt/BPM werden erkannt und die Tanz-Empfehlung verbessert/verifiziert.

## Phase 3 – Ausbau (ab Woche 10, optional)

- [ ] Weitere Dienste über Adapter-Interface: Apple Music, YouTube Music, Tidal/Deezer
- [ ] Nutzer-Feedback: „Passt nicht"-Meldung → Community-Korrekturen der Zuordnung
- [ ] Playlist-Analyse: ganze Spotify-Playlists auf einen Blick nach Tanz sortieren
- [ ] Offline-Modus: gecachte Ergebnisse ohne Netzwerk
- [ ] Optional: Hosting-Entscheidung (lokal vs. privat vs. öffentlich – öffentliche Bereitstellung nur mit ausdrücklicher Freigabe)

## Risiken & Gegenmaßnahmen

| Risiko | Maßnahme |
|---|---|
| Spotify API-Rate-Limits / Feature-Änderungen | Caching der Track-Features, Fallback auf Audio-Analysis |
| Unzuverlässige BPM-Erkennung | Mehrere Quellen kombinieren (Spotify + lokal + Community) |
| Lokales LLM zu langsam/ungenau | MVP bleibt ohne LLM nutzbar; LLM ist Verfeinerung, nicht Blocker |
| T Daten drift: Tanzstile/BPM-Regeln veralten | Regeln liegen als Daten vor, pflegbar ohne Deploy |
| NoScript/Adblock-Probleme wie beim Vorgänger | Keine Drittanbieter-Skripte, alles self-hosted |

## Nächste konkrete Schritte

1. ~~Spotify-App registrieren~~ – **entfällt** gemäß [ADR-0001](adr/0001-music-input-ohne-spotify.md).
2. ~~Phase-0-Gerüst aufsetzen~~ – **erledigt in PR #1**.
3. ~~Tanz-Zuordnungslogik mit Tests~~ – **erledigt in PR #2**.
4. Musikinput-Adapter implementieren: iTunes/Deezer-Suche + Preview-Download + librosa-BPM-Analyse (ADR-0001).
