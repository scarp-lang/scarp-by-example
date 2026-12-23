"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const filter = require("./applied-project-filter.js");

function element(options = {}) {
    const listeners = new Map();
    return {
        value: "", textContent: "", hidden: false, disabled: false, focused: false,
        ...options,
        addEventListener(name, handler) { listeners.set(name, handler); },
        event(name, data = {}) { listeners.get(name)?.(data); },
        focus() { this.focused = true; },
    };
}

function fakeIndex(href = "https://example.invalid/course/?existing=on#sources") {
    const input = element();
    const clear = element();
    const status = element();
    const panel = element({
        hidden: true,
        querySelector(name) {
            return new Map([
                ["input[type=search]", input],
                ["[data-clear-project-filter]", clear],
                ["[role=status]", status],
            ]).get(name);
        },
    });
    const cards = [
        element({
            dataset: {
                projectId: "receipt-rounding", projectEnglish: "Receipt policy",
                projectHindi: "रसीद राउंडिंग", projectHindiSummary: "दशमलव का हिसाब",
            },
            querySelector() { return { textContent: "Exact numbers and café" }; },
        }),
        element({
            dataset: {
                projectId: "room-booking", projectEnglish: "Room booking",
                projectHindi: "कमरा बुक करें", projectHindiSummary: "समय की सीमा",
            },
            querySelector() { return { textContent: "Calendar and interval" }; },
        }),
    ];
    const empty = element({ hidden: true });
    const root = {
        querySelector(selector) {
            return selector === "[data-project-filter]" ? panel : empty;
        },
        querySelectorAll() { return cards; },
    };
    const browser = element({ location: { href }, updates: 0 });
    browser.history = {
        state: { keep: 42 },
        replaceState(state, _, newUrl) {
            assert.deepEqual(state, { keep: 42 });
            browser.location.href = newUrl;
            browser.updates += 1;
        },
    };
    return { root, browser, input, clear, panel, status, cards, empty };
}

test("search words respect Unicode composition and bound the query", () => {
    assert.deepEqual(filter.words(" CAFÉ\tदशमलव "), ["café", "दशमलव"]);
    assert.deepEqual(filter.words("cafe\u0301"), ["café"]);
    assert.equal(Array.from(filter.bounded("🚴".repeat(140))).length, 96);
    assert.equal(filter.words("a b c d e f g h i j k l").length, 10);
    assert.equal(filter.included("a b c", ["b", "a"]), true);
    assert.equal(filter.included("a b c", ["b", "d"]), false);
});

test("shareable filter keeps unrelated query values and the hash", () => {
    const start = "https://example.invalid/a/?view=details#file";
    const selected = new URL(filter.replaceParam(start, "  रसीद  "));
    assert.equal(selected.searchParams.get("project-filter"), "रसीद");
    assert.equal(selected.searchParams.get("view"), "details");
    assert.equal(selected.hash, "#file");
    assert.equal(filter.replaceParam(selected.href, ""), start);
});

test("missing controls leave the full static catalog untouched", () => {
    const root = { querySelector() { return null; } };
    assert.equal(filter.init(root, {}), null);
});

test("initial filter comes from the URL and only reveals completed controls", () => {
    const env = fakeIndex("https://example.invalid/course/?project-filter=room");
    const instance = filter.init(env.root, env.browser);
    assert.equal(instance.visible(), 1);
    assert.equal(env.panel.hidden, false);
    assert.equal(env.cards[0].hidden, true);
    assert.equal(env.cards[1].hidden, false);
    assert.equal(env.browser.updates, 0);
    assert.match(env.status.textContent, /1 of 2/);
});

test("Hindi, English, NFC and zero-result feedback work through the real controller", () => {
    const env = fakeIndex();
    const instance = filter.init(env.root, env.browser);
    assert.equal(instance.visible(), 2);
    env.input.value = "रसीद cafe\u0301";
    env.input.event("input");
    assert.equal(instance.visible(), 1);
    assert.equal(env.cards[0].hidden, false);
    assert.equal(env.empty.hidden, true);
    env.input.value = "NO MATCH";
    env.input.event("input");
    assert.equal(instance.visible(), 0);
    assert.equal(env.empty.hidden, false);
    assert.match(env.status.textContent, /No projects/);
    env.clear.event("click");
    assert.equal(instance.visible(), 2);
    assert.equal(env.input.focused, true);
    assert.equal(env.clear.disabled, true);
    assert.equal(env.empty.hidden, true);
});

test("IME keystrokes wait for completion and back navigation restores without writing", () => {
    const env = fakeIndex();
    const instance = filter.init(env.root, env.browser);
    env.input.value = "समय";
    env.input.event("input", { isComposing: true });
    assert.equal(instance.visible(), 2);
    assert.equal(env.browser.updates, 0);
    env.input.event("compositionend");
    assert.equal(instance.visible(), 1);
    const previous = env.browser.updates;
    env.browser.location.href = "https://example.invalid/course/?project-filter=calendar";
    env.browser.event("popstate");
    assert.equal(instance.visible(), 1);
    assert.equal(env.input.value, "calendar");
    assert.equal(env.browser.updates, previous);
});

test("read-only or local preview history falls back to in-memory navigation", () => {
    const env = fakeIndex("file:///E:/course/index.html");
    env.browser.history.replaceState = () => { throw new Error("local history is read-only"); };
    const instance = filter.init(env.root, env.browser);
    env.input.value = "booking";
    assert.doesNotThrow(() => env.input.event("input"));
    assert.equal(instance.visible(), 1);
    env.clear.event("click");
    assert.equal(instance.visible(), 2);
});
