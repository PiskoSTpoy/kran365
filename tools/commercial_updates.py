"""Generate the Atom feed for tracked commercial pages from local HTML and sitemap.xml."""

from datetime import date
from html.parser import HTMLParser
from pathlib import Path
import xml.etree.ElementTree as ET


SITE = "https://kran365.ru"
FEED_NAME = "commercial-updates.xml"
HUB = "https://pubsubhubbub.appspot.com/"
SITEMAP_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
COMMERCIAL_PATHS = (
    "/",
    "/avtokrany/",
    "/geo/moskva/",
    "/geo/moskovskaya-oblast/",
    "/avtokrany/25-tonn/",
    "/avtokrany/32-tonn/",
    "/avtokrany/50-tonn/",
    "/avtovyshki/",
    "/avtovyshki/45-metrov/",
    "/avtovyshki/50-metrov/",
)


class PageMetadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_head = False
        self.title_parts = None
        self.titles = []
        self.canonicals = []

    def handle_starttag(self, tag, attrs):
        if tag == "head":
            self.in_head = True
        elif tag == "title" and self.in_head:
            self.title_parts = []
        elif tag == "link":
            values = dict(attrs)
            if "canonical" in (values.get("rel") or "").lower().split():
                self.canonicals.append((self.in_head, values.get("href")))

    def handle_data(self, text):
        if self.title_parts is not None:
            self.title_parts.append(text)

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False
        elif tag == "title" and self.title_parts is not None:
            self.titles.append("".join(self.title_parts).strip())
            self.title_parts = None


def build_feed(root: Path) -> bytes:
    """Return a complete Atom document without modifying any files."""
    sitemap = ET.parse(root / "sitemap.xml").getroot()
    tracked = {SITE + path for path in COMMERCIAL_PATHS}
    dates = {}
    for entry in sitemap.findall(SITEMAP_NS + "url"):
        url = entry.findtext(SITEMAP_NS + "loc")
        if url in tracked:
            if url in dates:
                raise ValueError(f"Duplicate commercial URL in sitemap.xml: {url}")
            lastmod = entry.findtext(SITEMAP_NS + "lastmod")
            if not lastmod:
                raise ValueError(f"Missing sitemap lastmod for {url}")
            dates[url] = date.fromisoformat(lastmod).isoformat() + "T00:00:00Z"

    missing = tracked.difference(dates)
    if missing:
        raise ValueError(f"Commercial URLs missing from sitemap.xml: {', '.join(sorted(missing))}")

    feed_url = f"{SITE}/{FEED_NAME}"
    feed = ET.Element("feed", {"xmlns": "http://www.w3.org/2005/Atom", "xml:lang": "ru"})
    ET.SubElement(feed, "id").text = feed_url
    ET.SubElement(feed, "title").text = "Обновления коммерческих страниц КРАН365"
    ET.SubElement(feed, "updated").text = max(dates.values())
    ET.SubElement(feed, "link", rel="alternate", href=SITE + "/", type="text/html")
    ET.SubElement(feed, "link", rel="self", href=feed_url, type="application/atom+xml")
    ET.SubElement(feed, "link", rel="hub", href=HUB)
    ET.SubElement(ET.SubElement(feed, "author"), "name").text = "КРАН365"

    for path in COMMERCIAL_PATHS:
        url = SITE + path
        page = PageMetadata()
        page.feed((root / path.strip("/") / "index.html").read_text(encoding="utf-8"))
        page.close()
        if page.canonicals != [(True, url)]:
            raise ValueError(f"Expected one self-canonical link in the HTML head for {url}")
        if len(page.titles) != 1 or not page.titles[0]:
            raise ValueError(f"Expected one non-empty title in the HTML head for {url}")

        entry = ET.SubElement(feed, "entry")
        ET.SubElement(entry, "id").text = url
        ET.SubElement(entry, "title").text = page.titles[0]
        ET.SubElement(entry, "updated").text = dates[url]
        ET.SubElement(entry, "link", rel="alternate", href=url, type="text/html")

    ET.indent(feed)
    return ET.tostring(feed, encoding="utf-8", xml_declaration=True) + b"\n"


if __name__ == "__main__":
    repository = Path(__file__).resolve().parents[1]
    (repository / FEED_NAME).write_bytes(build_feed(repository))
