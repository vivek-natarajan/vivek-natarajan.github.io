# site

Rules for this project. The rules in `../CLAUDE.md` also apply.

- **This repository is public.** Every file in it can be read by anyone, also this one, the README and the tests. Put no client name, account name, folder path or real value here. Use made-up examples.
- **A push to `main` publishes.** Commit or push only when VK asks.
- **The words on the pages are VK's.** Write them in VK's voice: short lines, lowercase starts, " - " between clauses, no bold and no bullets. Say only what is true of the project today. VK is "VK".
- **`<project>/live/` and `<project>/live.json` are written by the project's own build.** Do not edit them by hand. To change a preview, change the project and let its workflow push.
- **A page loads nothing from another server.** Scripts, styles and fonts are in `assets/`. Each page has a content rule (`default-src 'none'`), with no inline script or style. `python3 -m unittest test_site` checks this and every link. Run it after any change, and look at the page in a browser, at phone width too.
- **A brief for UI work has a Mechanisms line.** The README lists the mechanisms the site uses now, and when each would be wrong.
- **No build step.** Plain HTML, one stylesheet, one small script. Add a tool only when VK asks.
