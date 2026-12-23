/* A private, progressive filter for the applied project catalog only. */
(function () {
    "use strict";
    const queryKey = "project-filter";
    const codePointLimit = 96;
    const tokenLimit = 10;

    function bounded(value) {
        if (typeof value !== "string") return "";
        // Keep the input display and URL bounded without splitting surrogate pairs.
        return Array.from(value.slice(0, codePointLimit * 2)).slice(0, codePointLimit).join("");
    }

    function words(value) {
        return bounded(value).normalize("NFC").toLowerCase().trim().split(/\s+/u)
            .filter(Boolean).slice(0, tokenLimit);
    }

    function readIndex(card) {
        return [
            card.dataset.projectId,
            card.dataset.projectEnglish,
            card.dataset.projectHindi,
            card.querySelector("[data-project-summary]")?.textContent,
            card.dataset.projectHindiSummary,
        ].filter(Boolean).join(" ").normalize("NFC").toLowerCase();
    }

    function included(index, terms) {
        return terms.every((term) => index.includes(term));
    }

    function replaceParam(href, query) {
        const url = new URL(href);
        const text = bounded(query).trim();
        if (text) {
            url.searchParams.set(queryKey, text);
        } else {
            url.searchParams.delete(queryKey);
        }
        return url.href;
    }

    function showStatus(visible, total) {
        if (visible === total) return "Showing all " + total + " projects.";
        if (visible === 0) return "No projects match this filter.";
        return "Showing " + visible + " of " + total + " projects.";
    }

    function init(root, browser) {
        const panel = root.querySelector("[data-project-filter]");
        const input = panel?.querySelector("input[type=search]");
        const clear = panel?.querySelector("[data-clear-project-filter]");
        const status = panel?.querySelector("[role=status]");
        const empty = root.querySelector("[data-project-filter-empty]");
        if (!panel || !input || !clear || !status || !empty) return null;

        const entries = Array.from(root.querySelectorAll("[data-project-id]"), (card) => ({
            card: card,
            index: readIndex(card),
        }));
        if (!entries.length) return null;

        function restore() {
            const params = new URL(browser.location.href).searchParams;
            input.value = bounded(params.get(queryKey) || "");
        }

        function render() {
            const terms = words(input.value);
            let visible = 0;
            for (const entry of entries) {
                const match = included(entry.index, terms);
                entry.card.hidden = !match;
                if (match) visible += 1;
            }
            empty.hidden = visible !== 0;
            clear.disabled = !input.value;
            // Only announce meaningful count changes. This also avoids duplicate
            // announcements when equivalent normalization inputs are typed.
            const message = showStatus(visible, entries.length);
            if (status.textContent !== message) status.textContent = message;
        }

        function apply(save) {
            const now = bounded(input.value);
            if (now !== input.value) input.value = now;
            render();
            if (!save) return;
            try {
                const revised = replaceParam(browser.location.href, now);
                if (revised !== browser.location.href) {
                    browser.history.replaceState(browser.history.state, "", revised);
                }
            } catch (_) {
                // Some local file and sandbox previews cannot update history;
                // filtering still works and does not depend on retained storage.
            }
        }

        restore();
        panel.hidden = false;
        input.addEventListener("input", (event) => {
            if (!event.isComposing) apply(true);
        });
        input.addEventListener("compositionend", () => apply(true));
        clear.addEventListener("click", () => {
            input.value = "";
            apply(true);
            input.focus();
        });
        browser.addEventListener("popstate", () => {
            restore();
            apply(false);
        });
        apply(false);
        return { visible: () => entries.filter(({ card }) => !card.hidden).length };
    }

    if (typeof module !== "undefined" && module.exports) {
        module.exports = { bounded, words, included, replaceParam, showStatus, init };
    }
    if (typeof document !== "undefined") {
        const root = document.querySelector("[data-applied-project-index]");
        if (root) init(root, window);
    }
})();
