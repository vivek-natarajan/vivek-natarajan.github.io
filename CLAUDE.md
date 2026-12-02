# site

Rules for this project. The rules in `../CLAUDE.md` also apply.

- **This repository is public.** Every file in it can be read by anyone, also this one, the README and the tests. Put no client name, account name, folder path or real value here. Use made-up examples.
- **A push to `main` publishes.** Commit or push only when VK asks.
- **The words on the pages are VK's.** Write them in VK's voice: short lines, lowercase starts, " - " between clauses, no bold and no bullets. Say only what is true of the project today. VK is "VK".
- **Say what it does, simply** (VK, 3 Dec 2026: "needs to be a lot more simplified"). A project's lines are for someone who has never heard of it: what it does for them, in words they already have. Do not list what it is made of (VK on "python, age, the Secure Enclave, one html page": "does not add so much value"): use a short phrase that says a benefit. A metaphor comes after the plain explanation, never in place of it.
- **Every link has a note** (VK, 3 Dec 2026: "when someone hovers on it, you show a summary or a small description of what this is"). A word the reader may not know becomes a link to a page that explains it, with a note of one line. Check that the page you link to exists. A check fails when a link has no note.
- **`<project>/live/`, `<project>/live.json` and `<project>/download.json` are written by the project.** Do not edit them by hand. To change a preview or a download, change the project and let it publish. Run `git pull` here before any edit: the project pushes to this repository too.
- **The name is in the footer, not at the top** (VK, 2 Dec 2026: "remove VK at the top and make a footer instead"). Every page ends with the footer line. A check fails if a page names VK anywhere else.
- **A page loads nothing from another server.** Scripts, styles and fonts are in `assets/`. Each page has a content rule (`default-src 'none'`), with no inline script or style. `python3 -m unittest test_site` checks this and every link. Run it after any change, and look at the page in a browser, at phone width too.
- **A brief for UI work has a Mechanisms line.** The README lists the mechanisms the site uses now, and when each would be wrong.
- **No build step.** Plain HTML, one stylesheet, one small script. Add a tool only when VK asks.
