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
