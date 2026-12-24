"""Checks for the site: every link goes somewhere, and no page loads anything from outside.

    python3 -m unittest test_site

A project is a folder with an index.html. Its live preview (<project>/live/) is written by that project's own
build and is checked by that project's own tests, not here.
"""
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = HERE / "index.html"
PROJECTS = sorted(p.parent.name for p in HERE.glob("*/index.html"))
PAGES = [HOME, *(HERE / name / "index.html" for name in PROJECTS)]
LINK = re.compile(r'\b(href|src)="([^"]*)"')
OUTSIDE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:)?//", re.I)
# A project whose app updates itself: who signs its download.json, for what, and the public half of the release key.
# The app on someone's Mac holds the same three, and installs only what that signature covers.
SIGNED_BY = {
    "cloakroom": ("cloakroom-release", "cloakroom-update",
                  "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIKKtfwRZ5W2W9xO1vCT0SgkmbsWCONcigimRxjeNLU8Y"),
}


def file_for(page: Path, link: str) -> Path:
    """The file a local link opens: a folder opens its index.html."""
    path = (page.parent / link.split("#")[0].split("?")[0]).resolve()
    return path / "index.html" if path.is_dir() else path


class SiteTest(unittest.TestCase):
    def test_there_is_a_home_page_and_a_first_project(self):
        self.assertTrue(HOME.is_file())
        self.assertIn("cloakroom", PROJECTS)

    def test_every_link_goes_somewhere(self):
        for page in PAGES:
            links = LINK.findall(page.read_text())
            self.assertTrue(links, page)
            for kind, link in links:
                if OUTSIDE.match(link) or link.startswith("mailto:"):
                    continue
                target = file_for(page, link)
                self.assertTrue(target.is_file(), f"{page.relative_to(HERE)}: {link} goes nowhere")
                self.assertIn(HERE, target.parents, f"{page.relative_to(HERE)}: {link} leaves the site")

    def test_no_page_loads_anything_from_outside(self):
        # A link you click may go anywhere. A script, style, font, picture or frame comes from this site only.
        for page in PAGES:
            text = page.read_text()
            rules = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', text)
            self.assertIsNotNone(rules, page)
            self.assertIn("default-src 'none'", rules.group(1))
            self.assertNotIn("unsafe-inline", rules.group(1))
            for tag, kind, link in re.findall(r'<(\w+)\b[^>]*?\b(href|src)="([^"]*)"', text):
                if tag != "a":
                    self.assertFalse(OUTSIDE.match(link), f"{page.relative_to(HERE)}: <{tag}> loads {link}")
            self.assertNotRegex(text, r"<style|<script(?![^>]*\bsrc=)|\sstyle=", f"{page.relative_to(HERE)}: keep style and script in assets/")
        for sheet in (HERE / "assets").glob("*.css"):
            css = sheet.read_text()
            self.assertNotIn("@import", css)
            for url in re.findall(r"url\(\s*['\"]?([^'\")]+)", css):
                self.assertFalse(OUTSIDE.match(url), url)
                self.assertTrue((sheet.parent / url).is_file(), url)

    def test_the_home_page_opens_every_project(self):
        home = HOME.read_text()
        for name in PROJECTS:
            self.assertIn(f'href="{name}/"', home, f"the home page has no link to {name}/")

    def test_the_home_window_locks_with_the_projects_own_buttons(self):
        # cloakroom's window on the home page locks itself when the visitor reaches it. assets/site.js presses the lock
        # and open buttons inside the preview and reads the class the preview's body has while it is locked. The
        # preview is cloakroom's own build: if it renames one of these, the window just stays open, and nothing
        # would say so.
        home, script = HOME.read_text(), (HERE / "assets" / "site.js").read_text()
        frames = re.findall(r'<div class="window mini"[^>]*\bdata-shuts\b[^>]*>\s*<iframe\b[^>]*\bsrc="([^"]+)"', home)
        self.assertIn("cloakroom/live/", frames)
        for name in ('"lock-btn"', '"open-btn"', '"locked"', ".mini[data-shuts]"):
            self.assertIn(name, script)
        for src in frames:
            preview = (HERE / src / "index.html").read_text()
            for name in ('id="lock-btn"', 'id="open-btn"', 'classList.add("locked")', 'classList.remove("locked")'):
                self.assertIn(name, preview, f"{src} has no {name}")

    def test_a_project_page_frames_its_live_preview_and_links_to_it(self):
        for name in PROJECTS:
            page = (HERE / name / "index.html").read_text()
            self.assertRegex(page, r'<iframe\b[^>]*\bsrc="live/"', name)
            self.assertRegex(page, r'<iframe\b[^>]*\btitle="[^"]+"', name)        # a frame has a name for a screen reader
            self.assertRegex(page, r'<a\b[^>]*\bhref="live/"', name)              # if the frame fails, the link still works
            self.assertTrue((HERE / name / "live" / "index.html").is_file(), name)

    def test_a_preview_says_when_it_last_changed(self):
        for name in PROJECTS:
            stamp = json.loads((HERE / name / "live.json").read_text())
            self.assertRegex(stamp["updated"], r"^\d{4}-\d{2}-\d{2}$", name)
            self.assertIn('data-updated="live.json"', (HERE / name / "index.html").read_text(), name)

    def test_each_page_ends_with_the_footer_and_has_no_name_at_the_top(self):
        # VK, 2 Dec 2026: "remove VK at the top and make a footer instead". VK, 3 Dec 2026: "replace love with a
        # pixelated heart and instead of - VK make it 'by vk'".
        for page in PAGES:
            text = page.read_text()
            foot = re.search(r"<footer\b[^>]*>(.*?)</footer>", text, re.S)
            self.assertIsNotNone(foot, page)
            heart = re.search(r'made with\s*(<svg\b[^>]*>.*?</svg>)\s*by vk<', foot.group(1), re.S)
            self.assertIsNotNone(heart, f"{page.relative_to(HERE)}: the footer reads: made with (a heart) by vk")
            self.assertIn('aria-label="love"', heart.group(1))               # a screen reader says "made with love by vk"
            self.assertIn('shape-rendering="crispEdges"', heart.group(1))    # square pixels stay square
            self.assertNotRegex(heart.group(1), r"[cCqQsSaA]\s*-?\d", "a pixel heart has straight edges only")
            rest = re.sub(r"<footer\b.*?</footer>|<title>.*?</title>|<!--.*?-->", "", text[text.index("<body"):], flags=re.S)
            self.assertNotRegex(rest, r"(?i)\bvk\b", f"{page.relative_to(HERE)}: VK is named outside the footer")

    def test_a_change_of_page_carries_what_is_on_both_pages(self):
        # VK, 3 Dec 2026: "the transitions should show how the cool stuff shrinks into breadcrumbs or expands from
        # breadcrumbs". The site's name is on both pages (the headline at home, the line at the top of a project),
        # and so are a project's name and its window. Each travels under one name that both pages give it.
        css = (HERE / "assets" / "site.css").read_text()
        self.assertRegex(css, r"@view-transition\s*\{\s*navigation:\s*auto;?\s*\}")
        # Someone who asks for less motion gets a dissolve, and nothing flies: the names are given only otherwise.
        calm = css.index("@media (prefers-reduced-motion: no-preference) {")
        depth, close = 0, None
        for at in range(css.index("{", calm), len(css)):
            depth += {"{": 1, "}": -1}.get(css[at], 0)
            if depth == 0:
                close = at
                break
        for named in re.finditer(r"view-transition-name:", css):
            self.assertTrue(calm < named.start() < close, "a thing travels only for someone who has not asked for less motion")
        self.assertRegex(css[calm:close], r'\[data-carry="site"\]\s*\{[^}]*view-transition-name:\s*site-name')
        home = HOME.read_text()
        self.assertEqual(len(re.findall(r'<h1\b[^>]*data-carry="site"', home)), 1)
        names = ["site-name"]
        for name in PROJECTS:
            page = (HERE / name / "index.html").read_text()
            self.assertEqual(len(re.findall(r'<a\b[^>]*data-carry="site"', page)), 1, name)       # the way home
            self.assertRegex(page, rf'<body\b[^>]*data-project="{name}"', name)
            card = re.search(rf'<li\b[^>]*data-project="{name}"[^>]*>(.*?)</li>', home, re.S)
            self.assertIsNotNone(card, f"the home page's card for {name} does not say whose it is")
            for thing in ("name", "window"):
                self.assertEqual(len(re.findall(rf'data-carry="{thing}"', card.group(1))), 1, f"{name}: {thing} on the card")
                self.assertEqual(len(re.findall(rf'data-carry="{thing}"', page)), 1, f"{name}: {thing} on its page")
                rule = re.search(rf'\[data-project="{name}"\] \[data-carry="{thing}"\]\s*\{{[^}}]*view-transition-name:\s*([\w-]+)', css[calm:close])
                self.assertIsNotNone(rule, f"site.css gives {name}'s {thing} no name to travel under")
                names.append(rule.group(1))
        self.assertEqual(len(names), len(set(names)), "two things travel under one name")

    def test_every_link_says_what_it_opens(self):
        # VK, 3 Dec 2026: "when someone hovers on it, you show a summary or a small description of what this is.
        # You can do it for every place where there's a hyperlink."
        # A link's note is the element its aria-describedby names. One kind of link needs none: a project's card on
        # the home page (data-preview), because the card is already a running preview of what it opens.
        for page in PAGES:
            text = page.read_text()
            notes = re.findall(r'<span class="note" id="([\w-]+)" role="tooltip">\s*[^<\s]', text)
            self.assertEqual(len(notes), len(set(notes)), f"{page.relative_to(HERE)}: two notes share an id")
            for tag in re.findall(r"<a\b[^>]*>", text):
                if "data-preview" in tag:
                    continue
                named = re.search(r'aria-describedby="([\w-]+)"', tag)
                self.assertIsNotNone(named, f"{page.relative_to(HERE)}: this link has no note: {tag}")
                self.assertIn(named.group(1), notes, f"{page.relative_to(HERE)}: {tag} names a note that is not there")

    def test_a_hidden_note_takes_no_room(self):
        # On 3 Dec 2026 the notes were hidden with `visibility`. A hidden note under a word near the right edge then
        # reached past a phone's window, and the whole page scrolled sideways. A note is not there until wanted.
        css = (HERE / "assets" / "site.css").read_text()
        self.assertRegex(css, r"(?m)^\.note \{[^}]*display:\s*none")
        self.assertNotRegex(css, r"(?m)^\.note \{[^}]*visibility:\s*hidden")

    def test_a_note_names_cloakroom_when_it_says_what_cloakroom_does(self):
        # VK, 3 Dec 2026: a note "explains what it is and then suddenly it talks about how cloakroom is going to use
        # it without giving any context". So a note has two parts: what the thing is, then a line of its own that
        # says what the project does with it, and that line starts with the project's name.
        for name in PROJECTS:
            text = (HERE / name / "index.html").read_text()
            for tag, note in re.findall(r'(<a\b[^>]*target="_blank"[^>]*>).*?<span class="note"[^>]*>(.*?)</span></span>', text, re.S):
                use = re.search(r'<span class="use">([^<]+)</span>', note)
                self.assertIsNotNone(use, f"{name}: the note of {tag} does not say what {name} does with it")
                self.assertTrue(use.group(1).startswith(name + " "), f"{name}: {use.group(1)!r} must start with the project's name")
                what = note[:note.index("<span")].strip()
                self.assertTrue(what, tag)
                self.assertNotIn(name, what, f"{name}: the first line of a note says what the thing is, nothing about {name}")

    def test_a_link_to_another_site_opens_beside_this_page(self):
        # The visitor is in the middle of trying a project: a page about a word they did not know must not replace it.
        for page in PAGES:
            for tag in re.findall(r"<a\b[^>]*>", page.read_text()):
                link = re.search(r'href="([^"]*)"', tag).group(1)
                if OUTSIDE.match(link) and not link.endswith(".dmg"):
                    self.assertIn('target="_blank"', tag, tag)
                    self.assertRegex(tag, r'rel="[^"]*noopener', tag)

    def test_the_home_page_says_what_a_project_does_not_what_it_is_made_of(self):
        # VK, 3 Dec 2026, on "python, age, the Secure Enclave, one html page": "does not add so much value".
        self.assertNotRegex(HOME.read_text().lower(), r"python|html page|\bage\b")

    def test_a_project_page_leads_back_to_the_home_page(self):
        for name in PROJECTS:
            self.assertRegex((HERE / name / "index.html").read_text(), r'<a\b[^>]*\bhref="\.\./"', name)

    def test_a_download_says_what_it_is(self):
        # <project>/download.json is written by the project when it publishes a download. The page links to that file.
        for name in PROJECTS:
            about = HERE / name / "download.json"
            if not about.exists():
                continue
            told = json.loads(about.read_text())
            # The page and an installed app read these six names. The project may add a name, never change one.
            self.assertLessEqual({"version", "date", "size", "sha256", "minimum_macos", "url"}, set(told), name)
            self.assertRegex(told["url"], r"^https://github\.com/vivek-natarajan/vivek-natarajan\.github\.io/releases/download/[\w.-]+/[\w.-]+\.dmg$")
            self.assertRegex(told["date"], r"^\d{4}-\d{2}-\d{2}$")
            self.assertRegex(told["sha256"], r"^[0-9a-f]{64}$")
            self.assertRegex(told["minimum_macos"], r"^\d+(\.\d+)*$")
            self.assertTrue(told["version"])
            self.assertGreater(told["size"], 100_000)
            page = (HERE / name / "index.html").read_text()
            self.assertIn(f'href="{told["url"]}"', page, f"{name}: the page does not link to its download")
            self.assertIn('data-download="download.json"', page, name)
            self.assertIn("data-sha256", page, name)

    def test_a_download_an_app_updates_from_is_still_signed(self):
        # An app on someone's Mac reads <project>/download.json and download.json.sig, and installs only what the
        # signature covers. If one of the two is moved, or download.json is changed by hand (also only its spacing),
        # every installed app stops updating and nothing would say so. This asks the question the app asks.
        tool = shutil.which("ssh-keygen")
        for name in PROJECTS:
            note, signature = HERE / name / "download.json", HERE / name / "download.json.sig"
            if name not in SIGNED_BY:
                self.assertFalse(signature.exists(), f"{name}: a signature, and no key in SIGNED_BY to check it with")
                continue
            self.assertTrue(note.is_file() and signature.is_file(), f"{name}: installed apps read both files here")
            if not tool:
                self.skipTest("no ssh-keygen on this computer")
            signer, purpose, key = SIGNED_BY[name]
            with tempfile.TemporaryDirectory() as folder:
                signers = Path(folder) / "signers"
                signers.write_text(f'{signer} namespaces="{purpose}" {key}\n')
                asked = subprocess.run([tool, "-Y", "verify", "-f", str(signers), "-I", signer, "-n", purpose,
                                        "-s", str(signature)], input=note.read_bytes(), capture_output=True)
            self.assertEqual(asked.returncode, 0, f"{name}: download.json is not what its signature covers")

if __name__ == "__main__":
    unittest.main()
