// Two small jobs. The pages work without this file: a miniature is then cut off, not scaled, and no date shows.

// 1. A miniature is a project's real page at 1280 by 800, scaled to fit its frame.
for (const mini of document.querySelectorAll(".mini")) {
  const fit = () => mini.style.setProperty("--k", mini.clientWidth / 1280);
  new ResizeObserver(fit).observe(mini);
  fit();
}

// 2. Say when a preview last changed. The date comes from the project's own build (live.json), not from this site.
for (const stamp of document.querySelectorAll("[data-updated]")) {
  fetch(stamp.dataset.updated, { cache: "no-store" })
    .then(answer => (answer.ok ? answer.json() : null))
    .then(told => {
      if (!told || !/^\d{4}-\d{2}-\d{2}$/.test(told.updated)) return;
      const day = new Date(told.updated + "T00:00:00");
      stamp.textContent = "last changed " + day.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" });
    })
    .catch(() => {});
}
