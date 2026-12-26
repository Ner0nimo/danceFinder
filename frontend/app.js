// Dance-Finder PWA - App Logic

(function () {
    "use strict";

    const searchInput = document.getElementById("search-input");
    const searchButton = document.getElementById("search-button");
    const bpmInput = document.getElementById("bpm-input");
    const tsNumInput = document.getElementById("ts-num-input");
    const tsDenInput = document.getElementById("ts-den-input");
    const matchButton = document.getElementById("match-button");
    const resultsSection = document.getElementById("results-section");
    const resultsList = document.getElementById("results-list");
    const detailSection = document.getElementById("detail-section");
    const detailCard = document.getElementById("detail-card");

    function showSection(section) {
        resultsSection.hidden = section !== "results";
        detailSection.hidden = section !== "detail";
    }

    function confidenceBar(confidence) {
        if (confidence === null || confidence === undefined) {
            return "";
        }
        const percent = Math.round(confidence * 100);
        return (
            '<div class="confidence-bar">' +
            '<div class="confidence-fill" style="width: ' + percent + '%"></div>' +
            "</div>" +
            '<div class="confidence-text">Konfidenz: ' + percent + "%</div>"
        );
    }

    function renderMatches(matches) {
        resultsList.innerHTML = "";
        if (matches.length === 0) {
            const li = document.createElement("li");
            li.textContent = "Keine passenden Tanzstile gefunden.";
            resultsList.appendChild(li);
            return;
        }
        matches.forEach((match) => {
            const li = document.createElement("li");
            li.innerHTML =
                "<strong>" + match.name + "</strong>" +
                ' <span style="color: var(--text-secondary); font-size: 0.85rem;">(' + match.category + ")</span>" +
                confidenceBar(match.confidence) +
                '<div class="match-reason">' + match.reason + "</div>";
            li.addEventListener("click", () => showDetail(match));
            resultsList.appendChild(li);
        });
    }

    function showDetail(match) {
        const bpmText = match.bpm !== null && match.bpm !== undefined
            ? "<p><strong>BPM:</strong> " + match.bpm + "</p>"
            : "";
        detailCard.innerHTML =
            "<h2>" + match.name + "</h2>" +
            "<p><strong>Kategorie:</strong> " + match.category + "</p>" +
            bpmText +
            "<p><strong>Takt:</strong> " + match.time_signature + "</p>" +
            confidenceBar(match.confidence) +
            '<p class="match-reason">' + match.reason + "</p>";
        showSection("detail");
    }

    async function handleMatch() {
        const bpm = parseFloat(bpmInput.value);
        const tsNum = parseInt(tsNumInput.value, 10);
        const tsDen = parseInt(tsDenInput.value, 10);

        if (isNaN(bpm) || isNaN(tsNum) || isNaN(tsDen)) {
            alert("Bitte gültige Werte für BPM und Takt eingeben.");
            return;
        }

        try {
            const response = await fetch("/api/match", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    bpm: bpm,
                    time_signature_numerator: tsNum,
                    time_signature_denominator: tsDen,
                }),
            });

            if (!response.ok) {
                throw new Error("API error: " + response.status);
            }

            const data = await response.json();
            renderMatches(data.matches);
            showSection("results");
        } catch (error) {
            console.error("Match error:", error);
            alert("Fehler bei der Tanzstil-Suche. Bitte später erneut versuchen.");
        }
    }

    async function handleSearch() {
        const query = searchInput.value.trim();
        if (!query) return;
        // Phase 1: Spotify-Suche noch nicht implementiert.
        // Fallback: Zeige alle Tanzstile.
        try {
            const response = await fetch("/api/dance-styles");
            if (!response.ok) throw new Error("Failed to load dance styles");
            const data = await response.json();
            const matches = data.styles.map((s) => ({
                style_id: s.id,
                name: s.name,
                category: s.category,
                confidence: null,
                bpm: null,
                time_signature: s.time_signatures.map((ts) => ts.numerator + "/" + ts.denominator).join(", "),
                reason: "Alle verfügbaren Tanzstile",
            }));
            renderMatches(matches);
            showSection("results");
        } catch (error) {
            console.error("Error loading dance styles:", error);
        }
    }

    matchButton.addEventListener("click", handleMatch);
    searchButton.addEventListener("click", handleSearch);
    searchInput.addEventListener("keydown", (event) => {
        if (event.key === "Enter") handleSearch();
    });

    // Register service worker for PWA
    if ("serviceWorker" in navigator) {
        navigator.serviceWorker.register("/static/sw.js").catch((err) => {
            console.warn("ServiceWorker registration failed:", err);
        });
    }
})();
