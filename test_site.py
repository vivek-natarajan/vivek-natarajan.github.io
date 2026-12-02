"""Checks for the site: every link goes somewhere, and no page loads anything from outside.

    python3 -m unittest test_site

A project is a folder with an index.html. Its live preview (<project>/live/) is written by that project's own
build and is checked by that project's own tests, not here.
"""
import json
import re
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = HERE / "index.html"
PROJECTS = sorted(p.parent.name for p in HERE.glob("*/index.html"))
PAGES = [HOME, *(HERE / name / "index.html" for name in PROJECTS)]
LINK = re.compile(r'\b(href|src)="([^"]*)"')
OUTSIDE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:)?//", re.I)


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
        # VK, 2 Dec 2026: "remove VK at the top and make a footer instead".
        for page in PAGES:
            text = page.read_text()
            foot = re.search(r"<footer\b[^>]*>(.*?)</footer>", text, re.S)
            self.assertIsNotNone(foot, page)
            self.assertIn("VK", foot.group(1))
            self.assertNotIn("VK", re.sub(r"<footer\b.*?</footer>|<title>.*?</title>|<!--.*?-->", "", text[text.index("<body"):], flags=re.S),
                             f"{page.relative_to(HERE)}: VK is named outside the footer")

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


if __name__ == "__main__":
    unittest.main()
