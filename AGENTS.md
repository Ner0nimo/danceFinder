# AGENTS.md — dance-finder repository instructions

Diese Anweisungen gelten für alle Coding-Agenten, die in diesem Repository arbeiten. Sie regeln, *wie* gearbeitet wird; sie ersetzen nicht die Produkt- und Architektur-Entscheidungen in `docs/battleplan.md`.

## Erforderlicher Kontext

Vor jeder Änderung an Code oder Dokumentation:

1. Relevanten Quellcode, Tests und aktuellen Repo-Zustand prüfen (`git status`, `git log`).
2. Die zutreffenden Abschnitte von [docs/battleplan.md](docs/battleplan.md) lesen.
3. Relevante Architecture Decision Records in `docs/adr/` lesen.
4. Den autoritativen Besitzer jedes Zustands und die betroffenen öffentlichen Verträge der Änderung identifizieren.

`docs/battleplan.md` ist die Quelle für Produktvision, Phasen und Architektur-Invarianten. Offene Vorschläge dort dürfen nicht stillschweigend in bindende Entscheidungen umgewandelt werden.

## Produkt-Entscheidungen (mit dem Nutzer abgestimmt, bindend bis auf Widerruf)

| Thema | Entscheidung |
|---|---|
| Form | Web-App (PWA), installierbar, mobil nutzbar |
| Backend | Python 3.12+, FastAPI, Uvicorn, Pydantic v2 |
| Streaming-Dienste | MVP: Musikinput über **freie Such-APIs** (iTunes Search API und/oder Deezer API, ohne Authentifizierung) mit **lokaler BPM-Analyse** der 30s-Preview via `librosa`. Spotify ist **nicht Pflicht** – kann später als optionale Erweiterung ergänzt werden (OAuth2 + PKCE erst in Phase 3 für Playlists/eigene Bibliothek). Details: [ADR-0001](docs/adr/0001-music-input-ohne-spotify.md) |
| Lokales LLM | Phase 2: kleines lokales Audio-Modell (~1–3B Parameter, z. B. via ollama/whisper.cpp). MVP nutzt regelbasierte BPM/Takt-Analyse |
| Datenhaltung | SQLite für MVP, Schema so wählen, dass Postgres später möglich ist |
| Sprache | Deutsch für Doku und user-facing Texte, Englisch für Code und Kommentare |

## Architekturprinzipien

- **Backend ist autoritativ:** Alle Musik-API-Calls, Tanz-Zuordnungen und Audio-Analysen laufen serverseitig. Das Frontend erhält nur fertige Ergebnisse.
- **Tanz-Wissen ist Daten, nicht Code:** Tanzstile, BPM-Bereiche und Takt-Regeln liegen versioniert in `shared/dance_styles/` (JSON/YAML), pflegbar ohne Code-Deploy.
- **Pro Musik-Quelle ein Adapter** mit einheitlichem Interface (`search_tracks(query) -> list[TrackCandidate]`, `get_track_features(track_id) -> TrackFeatures`).
- **Lokales LLM austauschbar** hinter einem internen Backend-Interface, damit Modell/Anbieter ohne Frontend-Änderung wechselbar sind.
- **Datenschutz:** Keine Audio-Rohdaten verlassen das Gerät; keine Drittanbieter-Skripte/Tracker (bewusst kein NoScript-Problem wie beim Vorgänger). Secrets nur via Umgebungsvariablen (`.env`, nicht committen; `.env.example` pflegen).

## Engineering-Prinzipien

### Funktions- und API-Design

1. **Verträge vollständig erfüllen.** Unsichere Eingaben an Systemgrenzen validieren (Pydantic), Invarianzen an Mutationsgrenzen durchsetzen, Fehler explizit melden – keine stillen Fallbacks, die Programmierfehler verbergen.
2. **Signaturen mit Semantik.** `Result`-/`Optional`-Muster bzw. explizite Exceptions für fachliche Fehler; keine Sentinel-Werte oder mehrdeutigen Rückgaben.
3. **Konsistente Abstraktionsebene.** Orchestrierung (API-Layer) von Implementierung (Spotify-Client, Tanz-Engine, LLM) trennen.
4. **Zustands-Eigentum explizit machen.** Keine doppelt gehaltenen, independently mutable Kopien autoritativen Zustands (z. B. Track-Cache mit dokumentierter Invalidation).
5. **Nebenwirkungen sichtbar machen.** Kein versteckter Global-State, keine implizite IO in der Kernlogik.
6. **Testbarkeit:** Kernlogik (Tanz-Zuordnung, Feature-Fusion) ohne Netzwerk, externes API und UI testbar halten.

### Fehlerbehandlung und Trust Boundaries

- Antworten externer Musik-APIs (iTunes, Deezer, ggf. später Spotify), hochgeladene Audiodateien und Tanzstil-Daten als ungesicherte Eingaben behandeln; an den Grenzen validieren und strukturierte, actionable Fehler zurückgeben.
- Fehlgeschlagene Operationen und Invarian violations niemals stillschweigend ignorieren; ununterstütztes Verhalten explizit markieren, keine täuschend „fertigen" Platzhalter.
- Keine Tests schwächen, löschen oder überspringen, nur um eine Änderung passing zu bekommen.

## Abhängigkeiten

- Bevorzugt maintained Dependencies mit offizieller Doku; neue Abhängigkeiten begründen.
- Versionen bewusst pinnen bzw. einschränken (`requirements.txt` / `pyproject.toml` mit Versions-Constraints), Major-Upgrades reviewen.
- Keine produktive Infrastruktur-Entscheidung nur aus Präferenz; bei consequential Choices ADR in `docs/adr/` anlegen.
- Dependency-Änderungen auf die jeweilige Aufgabe scoped halten.

## Tests und Quality Gates

Während der Iteration die schmälsten relevanten Tests fahren, vor Review die applicable Checks:

- `ruff check` und `ruff format --check` (oder äquivalentes Lint/Format-Setup)
- `pytest` (Unit-Tests insb. für die Tanz-Zuordnungslogik: Grenzfälle BPM, ungewöhnliche Takte; API-Mocks für Spotify)
- Build/Smoke-Check: Backend startet lokal, `/health` antwortet, Frontend wird ausgeliefert

Zu geändertem Verhalten Tests hinzufügen bzw. aktualisieren. Keinen Check als „passing" melden, der nicht tatsächlich erfolgreich lief; wenn ein Check nicht laufen kann, begründen.

## Architektur-Entscheidungen und Dokumentation

- Akzeptierte ADRs in `docs/adr/` befolgen; nicht stillschweigend overrulen. Bei neuem Beweis gegen eine bindende Entscheidung: Konflikt erklären und ADR-Update/-Ersatz vorschlagen (inkl. Migrations- und Kompatibilitäts-Auswirkung).
- Meaningful architectural choices als ADR in `docs/adr/` festhalten (Kontext, Problem, Alternativen, Entscheidung, Konsequenzen, Revisions-Kriterien).
- Doku aktualisieren, wenn öffentliche APIs, Datenschemata oder beobachtbares Verhalten sich ändern. Dieses File bleibt auf Agent-/Contributor-Verhalten fokussiert; Spezifikationen werden verlinkt, nicht kopiert.

## Repository-Workflow

- Aufgabenspezifische Branches arbeiten (`vibe/<slug>-<suffix>`), Pull Requests gegen `main`; nie direkt auf `main` pushen.
- Änderungen fokussiert, reviewbar und unabhängig testbar halten.
- Vor dem Commit Diff prüfen; keine unrelated Formatierungs- oder Generierungs-Artefakte.
- Keine unrelated persönlichen Dateien oder anderen Projekte auf dem Rechner des Entwicklers durchsuchen.

## Abschluss-Report

Für jede substantielle Aufgabe berichten:

- Implementiertes Verhalten und wichtige Design-Entscheidungen.
- Geänderte Dateien und Änderungen an öffentlichen APIs/Schemata.
- Tatsächlich ausgeführte Tests und Checks, inkl. Fehlschläge oder Auslassungen.
- Performance-Auswirkungen bzw. Messungen, falls relevant.
- Hinzugefügte/geänderte ADRs.
- Bekannte Limitationen und verbleibende Arbeit.

Kein „fertig" melden für Verhalten, das nur gestubbt, ungetestet oder von einer ungelösten Entscheidung abhängig ist.
