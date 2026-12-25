// Dance-Finder PWA - App Logic

(function () {
    "use strict";

    const searchInput = document.getElementById("search-input");
    const searchButton = document.getElementById("search-button");
    const resultsSection = document.getElementById("results-section");
    const resultsList = document.getElementById("results-list");
    const detailSection = document.getElementById("detail-section");
    const detailCard = document.getElementById("detail-card");

    function showSection(section) {
        resultsSection.hidden = section !== "results";
        detailSection.hidden = section !== "detail";
    }

    async function loadDanceStyles() {
        try {
            const response = await fetch("/api/dance-styles");
            if (!response.ok) throw new Error("Failed to load dance styles");
            return await response.json();
        } catch (error) {
            console.error("Error loading dance styles:", error);
            return { styles: [] };
        }
    }

    function renderDanceStylesList(styles) {
        resultsList.innerHTML = "";
        if (styles.length === 0) {
            const li = document.createElement("li");
            li.textContent = "Keine Tanzstile gefunden.";
            resultsList.appendChild(li);
            return;
        }
        styles.forEach((style) => {
            const li = document.createElement("li");
            li.textContent = style.name + " (" + style.category + ")";
            li.addEventListener("click", () => showDetail(style));
            resultsList.appendChild(li);
        });
    }

    function showDetail(style) {
        const bpmRange = style.bpm_min + "–" + style.bpm_max + " BPM";
        const timeSigs = style.time_signatures
            .map((ts) => ts.numerator + "/" + ts.denominator)
            .join(", ");
        detailCard.innerHTML =
            "<h2>" + style.name + "</h2>" +
            "<p><strong>Kategorie:</strong> " + style.category + "</p>" +
            "<p><strong>BPM:</strong> " + bpmRange + "</p>" +
            "<p><strong>Takt:</strong> " + timeSigs + "</p>" +
            (style.description ? "<p>" + style.description + "</p>" : "");
        showSection("detail");
    }

    async function handleSearch() {
        const query = searchInput.value.trim();
        if (!query) return;
        // Phase 0: Spotify-Suche noch nicht implementiert.
        // Zeige verfuegbare Tanzstile als Platzhalter.
        const data = await loadDanceStyles();
        renderDanceStylesList(data.styles);
        showSection("results");
    }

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
