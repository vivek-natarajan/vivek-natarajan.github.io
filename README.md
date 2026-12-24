# site

VK's personal site: small tools VK builds. Each project runs on its own page, so a visitor tries the real thing.

- **Home** (`index.html`): one entry per project. The entry is a miniature of the project's real page, running, with a label beside it. cloakroom's window locks itself when the visitor reaches it: once the whole window is in view, it presses the app's own lock, and the app plays its own animation. On most phones the whole window is in view from the start, so it locks 2.5 s after the app opens. Back at the top, or with the window half out of view, it opens again. Someone who asks for less motion sees it open.
- **A project** (`cloakroom/index.html`): the project's page at full size, working, and a few lines about it.
- **A live preview** (`cloakroom/live/`): the project's own repository builds this folder and pushes it here. This site does not edit it. `cloakroom/live.json` holds the day the preview last changed.
- **A download** (`cloakroom/download.json`): the project writes this file when it publishes something to download. It holds the version, date, size, checksum, the oldest macOS it runs on, and the link. The file to download is not in this folder: it is an asset of a release of this repository (`cloakroom-mac`), and a new one takes the place of the old one, so the link stays the same. Beside it is `cloakroom/download.json.sig`, the project's signature of that file. The cloakroom app on someone's Mac reads both to update itself, so the two files keep their names, their place and their six fields.
- **The footer**: every page ends the same way: a line across the page, and under it "made with (a heart) by vk" and the site's name. The heart is drawn in 7 by 6 square pixels and beats twice when the pointer is on the line. No page has a name at the top; a project's page leads back to the home page by the site's name. A page is at least as tall as the window, so the footer sits at the bottom.
- **From one page to another**: what is on both pages travels. The site's name shrinks from the headline into the line at the top of a project's page, and the project's small window and name grow into the big ones. Going back is the same, reversed. The browser does it (a view transition between two pages, set in `assets/site.css`); a browser that cannot simply changes page. It takes under half a second. Someone who asks for less motion gets the pages dissolving into each other, and a still heart.
- **A link with a note**: every link says what it opens before you open it. A note for a link to another site has two parts: what the thing is, then a line of its own that starts with the project's name and says what the project does with it. The note shows when the pointer rests on the link or the keyboard reaches it, and Escape puts it away. A finger cannot hover: on a touch screen the first press on a link to another site shows its note, and the second opens it. A link to another site opens beside the page. One kind of link has no note: a project's card on the home page, because the card is already a running preview.

## Run it

```sh
python3 -m http.server 8000 --bind 127.0.0.1     # then open http://127.0.0.1:8000
python3 -m unittest test_site                    # the checks
```

There is no build step. The pages are plain HTML with one stylesheet and one small script in `assets/`.

The checks fail when a link goes nowhere, when a page loads a script, style, font, picture or frame from another server, when the home page has no entry for a project folder, when a page has no footer, when a project's page does not link to the download that its `download.json` names, when a `download.json` that installed apps update from no longer matches its signature, or when the preview in a home window that locks itself no longer has the lock and open buttons the home page presses.

## How a preview updates itself

```
push to the project's repository (cloakroom, private)
  → its workflow tests the preview and builds it: the page, its fonts and made-up accounts
  → the workflow pushes only that folder to cloakroom/live/ here, and writes the day to cloakroom/live.json
  → GitHub Pages publishes this repository again
```

The project's repository holds a deploy key that can write to this repository only. This repository holds no key to the project.

## Add a project

1. Make a folder with an `index.html`. Copy `cloakroom/index.html` and change the words.
2. Add an entry for it to the list in `index.html`, with `data-project="<name>"` on the entry, and `data-carry="name"` and `data-carry="window"` on its name and its miniature. Give the project's page `data-project` on `<body>` and the same two marks on its big name and its window, and `data-carry="site"` on the way home. Then add the project's two lines to the block "Going from one page to another" in `assets/site.css`. A check fails until all of this is there.
3. In the project's own repository, add a build that makes a static folder, and a workflow that pushes it to `<project>/live/` here. In cloakroom these are `preview/` and `.github/workflows/preview.yml`.

A project that cannot run without a server gets a film or pictures on its page. Do not build a page that pretends to work.

A project with something to download publishes it from its own repository: the file as a release asset here, and its facts in `<project>/download.json`. In cloakroom this is `share/publish_app.sh`. The page says plainly what the file needs and what the visitor will be asked, also the steps a visitor would rather not have (for cloakroom: macOS blocks an app that is not signed with Apple).

## Design

The site is a wall, and each project is a window in it. The wall is one flat blue with one typeface (Bricolage Grotesque, in `assets/fonts/`). A window shows the project's real page with a hard shadow. A project keeps its own look inside its window.

The words are VK's, in short lines. They say what a project does for the person reading, in words that person already has: not what it is made of. A word the reader may not know (the name of a tool, a part of the Mac) is a link with a note, and the sentence still reads without the note.

**Mechanisms** (names from [Interface Lineage](https://interfacelineage.com)):

- [Show the object](https://interfacelineage.com/show-the-object): a project page opens with the project itself, running. *Wrong when* the project has nothing true to show in a browser: then use a film.
- [Embed by Reference](https://interfacelineage.com/embed-by-reference): the window is drawn from the project's own build and follows it. The caption says when it last changed, and a plain link sits beside the frame. *Wrong when* this site cannot vouch for the source: frame only VK's own projects.
- [Defer to content](https://interfacelineage.com/defer-to-content): the wall and its type stay quiet around the window. *Wrong for* what a first visitor must know: the caption that says the accounts are made up stays in plain view.
- [No theater](https://interfacelineage.com/no-theater): no pulsing "live" dot and no pretend Touch ID. The page says what the preview is and what it is not.
- [Be consistent, not uniform](https://interfacelineage.com/be-consistent-not-uniform): the site does not copy a project's look. Things that act differently look different: the home miniature is a picture that opens the project and says "open it"; the window on the project page is the working page.
- [Hover/Press to Reveal](https://interfacelineage.com/hover-press-to-reveal): a link's note stays off the page until the pointer rests on the link, after a short beat. *Wrong for* what a visitor must know to use the page: that is written in the sentence, never only in a note.
- [The finger is not the mouse](https://interfacelineage.com/the-finger-is-not-the-mouse): a phone has no hover, so a press stands in for it on links to another site. Links inside the site open at the first press: a second press to go home would be a cost with nothing learned.
- [Clarity first](https://interfacelineage.com/clarity-first): a note is dark words on white at a size that reads, not small grey text.
- [Signifiers without clutter](https://interfacelineage.com/signifiers-without-clutter): the underline is the one cue that a word opens something. No icon beside each word.
- [Shared Element Transition](https://interfacelineage.com/shared-element-transition): the thing itself goes from its old place and size to its new ones, so nobody hunts for it on the new page. *Wrong when* it would hold someone up, so it is short; and for someone who asks for less motion, who gets a dissolve.
- [Animate the cause](https://interfacelineage.com/animate-the-cause): only what is on both pages moves, and it moves to where it now is. Nothing else flies in for show.
- [Animate the cause](https://interfacelineage.com/animate-the-cause) on the home window, not [Track one to one](https://interfacelineage.com/track-one-to-one): the window locks with the app's own lock button, so the padlock that locks it is what moves. It plays once, when the whole window is in view, and is not tied to the scroll bar: in the app a lock is one press, with nothing half-locked to show, and on most phones the page does not scroll at all. *Wrong when* the thing has steps in between that a visitor should see, like a slider: then let it follow the scroll one to one.
- [Easter eggs are a gift](https://interfacelineage.com/easter-eggs-are-a-gift): the heart that beats under the pointer. It does no job and sits in the footer, away from anything a visitor must read.

## Status

2 Dec 2026: published at https://vivek-natarajan.github.io/ with GitHub Pages, from the `main` branch of the repository `vivek-natarajan.github.io`. The two pages and the cloakroom preview work in light and dark and at phone width. cloakroom for Mac can be downloaded from its page. 15 checks pass.

3 Dec 2026: simpler words on both pages, links with notes, and a new footer, after VK read the live site. Then, from VK's next notes: the story of the name told in full, "protected by your fingerprint" in the tagline, and notes in two parts. Then: the footer reads "made with (a pixel heart) by vk", and a change of page carries the site's name, the project's name and its window across. Two faults found and mended on the way: hidden notes made the page scroll sideways on a phone, and the Tab key started inside the home page's miniature. Last: a place for a project's small pieces around its window was added and taken off the same day. VK wants them shown only when they are ready, and beside the window, not on it. 15 checks pass.

4 Dec 2026: the install steps on the cloakroom page follow the new Mac app (version 2026.12.04.2030): the first press is Set up, the app opens in its own window, and it updates itself (about once a day, from Applications). A check now asks whether `download.json` still matches its signature, the question an installed app asks before it updates. 16 checks pass.

24 Dec 2026: cloakroom's window on the home page locks itself when the visitor reaches it, with the app's own lock. VK left the choice open: it locks once the whole window is in view, not bit by bit with the scroll bar. On a phone, where the page does not scroll, it locks 2.5 s after the app opens. A check holds the names of the buttons it presses. Also: on a phone the download facts break between facts, never inside one. 17 checks pass.
