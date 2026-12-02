// Three small jobs. The pages work without this file: a miniature is then cut off, not scaled, and no date shows.

const told = file => fetch(file, { cache: "no-store" }).then(answer => (answer.ok ? answer.json() : null)).catch(() => null);
const day = text => /^\d{4}-\d{2}-\d{2}$/.test(text || "")
  ? new Date(text + "T00:00:00").toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : "";

// 1. A miniature is a project's real page at 1280 by 800, scaled to fit its frame.
for (const mini of document.querySelectorAll(".mini")) {
  const fit = () => mini.style.setProperty("--k", mini.clientWidth / 1280);
  new ResizeObserver(fit).observe(mini);
  fit();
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
