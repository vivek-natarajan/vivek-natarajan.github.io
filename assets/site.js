// Five small jobs. The pages work without this file: a miniature is then cut off, not scaled, no date shows, a
// note can run off the side of a narrow window, and a project's small pieces are not shown.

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
    const more = [day(file.date), file.size > 0 ? (file.size / 1e6).toFixed(1) + " MB" : ""].filter(Boolean);
    if (more.length) facts.textContent += " · " + more.join(" · ");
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

// 5. A project's own small pieces, around its window on the home page. The project lists them in
//    live/components.json (id, name, says, path, width, height) and this page frames each one. Nothing about them is
//    written in this site, so a piece the project adds or changes shows up here by itself.
for (const parts of document.querySelectorAll("[data-parts]")) {
  const list = parts.dataset.parts, folder = list.slice(0, list.lastIndexOf("/") + 1);
  told(list).then(pieces => {
    if (!Array.isArray(pieces)) return;
    for (const piece of pieces) {
      // Only a page inside the project's own folder, at a sane size.
      if (!/^[\w/-]+\/index\.html$/.test(piece.path || "") || !(piece.width > 0 && piece.width <= 600) || !(piece.height > 0 && piece.height <= 400)) continue;
      const part = document.createElement("div"), frame = document.createElement("iframe");
      part.className = "part";
      part.style.setProperty("--pw", piece.width);
      part.style.setProperty("--ph", piece.height);
      frame.src = folder + piece.path.replace(/index\.html$/, "");
      frame.title = [piece.name, piece.says].filter(Boolean).join(": ");
      frame.loading = "lazy";
      frame.setAttribute("scrolling", "no");
      part.append(frame);
      parts.append(part);
    }
    // A piece is shown a little smaller than life, and smaller still where the window is narrower than the piece.
    const fit = () => parts.querySelectorAll(".part").forEach(part =>
      part.style.setProperty("--pk", Math.min(0.8, parts.clientWidth / part.style.getPropertyValue("--pw"))));
    new ResizeObserver(fit).observe(parts);
    fit();
  });
}
