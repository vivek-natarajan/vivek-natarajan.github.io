// Five small jobs. The pages work without this file: a miniature is then cut off, not scaled, and stays open, no date
// shows, and a note can run off the side of a narrow window.

const told = file => fetch(file, { cache: "no-store" }).then(answer => (answer.ok ? answer.json() : null)).catch(() => null);
const day = text => /^\d{4}-\d{2}-\d{2}$/.test(text || "")
  ? new Date(text + "T00:00:00").toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : "";

// 1. A miniature is a project's real page at 1280 by 800, scaled to fit its frame.
//    It is a picture: the page inside must not take the keyboard. (cloakroom puts the cursor in its search field
//    when it opens. Left alone, a person using the Tab key would start inside the miniature and have to pass every
//    control in it.) The page inside is this site's own, so this page can reach in and switch its controls off.
for (const mini of document.querySelectorAll(".mini")) {
  const fit = () => mini.style.setProperty("--k", mini.clientWidth / 1280);
  new ResizeObserver(fit).observe(mini);
  fit();
  const frame = mini.querySelector("iframe");
  const still = () => { try { frame.contentDocument.documentElement.inert = true; } catch (cannot) {} };
  frame.addEventListener("load", still);
  still();
}

// 2. Say when a preview last changed. The date comes from the project's own build (live.json), not from this site.
for (const stamp of document.querySelectorAll("[data-updated]")) {
  told(stamp.dataset.updated).then(preview => {
    if (preview && day(preview.updated)) stamp.textContent = "last changed " + day(preview.updated);
  });
}

// 3. Say what a download is: the day it was made, its size and its checksum. The project writes these to its
//    download.json when it publishes the file.
for (const facts of document.querySelectorAll("[data-download]")) {
  told(facts.dataset.download).then(file => {
    if (!file) return;
    // A narrow window breaks the line between facts, never inside one ("3.7 MB", "4 Dec 2026"), and keeps each dot
    // with the fact before it.
    const more = [day(file.date), file.size > 0 ? (file.size / 1e6).toFixed(1) + " MB" : ""].filter(Boolean)
      .map(fact => fact.replace(/ /g, "\u00a0"));
    if (more.length) facts.textContent += "\u00a0· " + more.join("\u00a0· ");
    const sum = document.querySelector("[data-sha256]");
    if (sum && /^[0-9a-f]{64}$/.test(file.sha256 || "")) sum.textContent = "sha256 " + file.sha256;
  });
}

// 4. A link with a note (the style sheet shows the note on hover and on keyboard focus). Here: keep the note inside
//    the window, let Escape put it away, and stand in for hover on a touch screen. A finger cannot hover, so the
//    first press on a link to another site shows its note and the second press opens it.
const terms = [...document.querySelectorAll(".term")];
const shut = keep => terms.forEach(term => { if (term !== keep) term.classList.remove("open"); });
for (const term of terms) {
  const link = term.querySelector("a"), note = term.querySelector(".note");
  if (!link || !note) continue;
  const place = () => {
    term.classList.remove("hush");
    note.style.setProperty("--dx", "0px");
    const box = note.getBoundingClientRect(), edge = document.documentElement.clientWidth - 12;
    if (box.right > edge) note.style.setProperty("--dx", Math.max(edge - box.right, 12 - box.left) + "px");
    else if (box.left < 12) note.style.setProperty("--dx", 12 - box.left + "px");
  };
  term.addEventListener("pointerenter", place);
  term.addEventListener("focusin", place);
  term.addEventListener("pointerleave", () => term.classList.remove("hush"));
  link.addEventListener("click", press => {
    if (link.target !== "_blank" || !matchMedia("(hover: none)").matches || term.classList.contains("open")) return;
    press.preventDefault();
    shut(term);
    term.classList.add("open");
    place();
  });
}
document.addEventListener("click", press => { if (!press.target.closest(".term")) shut(); });
document.addEventListener("keydown", key => {
  if (key.key !== "Escape") return;
  shut();
  terms.forEach(term => { if (term.matches(":hover, :focus-within")) term.classList.add("hush"); });
});

// 5. A window on the home page with data-shuts locks itself once the whole window is in view (or fills the screen,
//    when it is taller): the open app has been in view for 0.7 s after the visitor scrolled to it, or for 2.5 s if
//    they have not scrolled (on most phones the whole window is in view from the start, and the page cannot scroll).
//    It presses the lock button inside the frame, so the lock and its animation are the project's own. It opens again
//    at the top with the window cut off, or once the window is half out of view. It locks at one press, as in the
//    app, so it is not tied to the scroll bar. Someone who asks for less motion sees it open.
for (const mini of document.querySelectorAll(".mini[data-shuts]")) {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) continue;
  const frame = mini.querySelector("iframe");
  const inside = () => { try { return frame.contentDocument; } catch (cannot) { return null; } };
  let locked = false, calm = 0, timer = 0, seen = 0;    // seen: since when the open app has been in view
  const wanted = () => {
    const box = mini.getBoundingClientRect(), most = Math.min(box.height, innerHeight);
    const shown = Math.max(0, Math.min(box.bottom, innerHeight) - Math.max(box.top, 0));
    return shown >= most * .98 ? true : shown < most * .5 || scrollY <= 2 ? false : locked;
  };
  const later = ms => { clearTimeout(timer); timer = setTimeout(act, ms); };
  const act = () => {
    timer = 0;
    const want = wanted();
    if (want === locked) return;
    const page = inside(), button = page && page.getElementById(want ? "lock-btn" : "open-btn");
    const ready = button && !button.hidden && !button.disabled && page.body.classList.contains("locked") === locked
      && performance.now() >= calm && !document.hidden;    // a hidden page would skip the animation
    if (!ready) { seen = 0; return later(300); }
    if (want) {
      seen = seen || performance.now();
      const left = seen + (scrollY <= 2 ? 2500 : 700) - performance.now();
      if (left > 0) return later(left);
    }
    button.click();
    locked = want;
    seen = 0;
    calm = performance.now() + 1400;                // one animation at a time
  };
  const look = () => {
    const want = wanted();
    if (want === locked) { clearTimeout(timer); timer = 0; seen = 0; }
    else if (!timer || !want) later(0);
  };
  addEventListener("scroll", look, { passive: true });
  addEventListener("resize", look);
  look();
}
