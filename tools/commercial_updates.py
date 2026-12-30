"""Syndicate tracked commercial pages and their latest committed content updates."""

from datetime import date, datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

from fix_sitemap_lastmod import visible_hash


SITE = "https://kran365.ru"
FEED_NAME = "commercial-updates.xml"
FEED_TITLE = "Обновления коммерческих страниц КРАН365"
HUB = "https://pubsubhubbub.appspot.com/"
SITEMAP_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
COMMERCIAL_PATHS = (
    "/dlya-organizaciy/zayavka-k-dogovoru/",
    "/avtokrany/kitayskie/",
    "/uslugi/avtokran-i-avtovyshka/",
    "/",
    "/avtokrany/",
    "/geo/moskva/",
    "/geo/moskovskaya-oblast/",
    "/avtokrany/25-tonn/",
    "/avtokrany/32-tonn/",
    "/avtokrany/35-tonn/",
    "/avtokrany/80-tonn/",
    "/avtokrany/120-tonn/",
    "/avtokrany/vezdehod/",
    "/avtokrany/50-tonn/",
    "/avtokrany/150-tonn/",
    "/avtokrany/160-tonn/",
    "/avtokrany/250-tonn/",
    "/avtokrany/16-tonn/",
    "/korotkobaznye-gorodskie-krany/",
    "/avtokrany/40-tonn/",
    "/avtokrany/60-tonn/",
    "/avtokrany/70-tonn/",
    "/avtokrany/90-tonn/",
    "/avtokrany/100-tonn/",
    "/avtokrany/200-tonn/",
    "/avtokrany/marki/ivanovec/",
    "/avtokrany/marki/galichanin/",
    "/avtokrany/marki/klincy/",
    "/avtokrany/marki/grove/",
    "/avtokrany/marki/kato/",
    "/avtokrany/marki/zoomlion/",
    "/avtokrany/marki/terex/",
    "/avtovyshki/",
    "/avtovyshki/16-metrov/",
    "/avtovyshki/18-metrov/",
    "/avtovyshki/21-metrov/",
    "/avtovyshki/20-metrov/",
    "/avtovyshki/22-metra/",
    "/avtovyshki/24-metra/",
    "/avtovyshki/25-metrov/",
    "/avtovyshki/na-chas/",
    "/avtovyshki/s-lyulkoy/",
    "/avtovyshki/moskovskaya-oblast/",
    "/avtovyshki/teleskopicheskaya/",
    "/avtovyshki/28-metrov/",
    "/avtovyshki/30-metrov/",
    "/avtovyshki/35-metrov/",
    "/avtovyshki/vezdehod/",
    "/avtovyshki/32-metrov/",
    "/avtovyshki/40-metrov/",
    "/avtovyshki/45-metrov/",
    "/avtovyshki/50-metrov/",
    "/avtovyshki/60-70-metrov/",
    "/kozlovye-krany/",
    "/avtokrany/marki/sany/",
    "/pnevmokolesnye-krany/",
    "/krany-na-spetsshassi-all-terrain/",
    "/avtokrany/strela-21-metrov/",
    "/avtokrany/strela-28-metrov/",
    "/avtokrany/strela-30-metrov/",
    "/avtokrany/strela-34-metrov/",
    "/avtokrany/strela-40-metrov/",
    "/avtokrany/strela-46-metrov/",
    "/avtokrany/strela-50-metrov/",
    "/avtokrany/strela-56-metrov/",
    "/avtokrany/strela-60-metrov/",
    "/avtokrany/strela-70-metrov/",
    "/bashennye-krany/",
    "/bystromontiruemye-bashennye-krany/",
    "/samomontiruyushchiesya-bashennye-krany/",
    "/mini-krany-paukoobraznye/",
    "/avtokrany/marki/xcmg/",
    "/avtokrany/marki/liebherr/",
    "/uslugi/",
    "/uslugi/podem-na-kryshu/",
    "/uslugi/avtovyshka-dlya-montazha-vyvesok/",
    "/uslugi/avtovyshka-dlya-zameny-svetilnikov/",
    "/uslugi/avtovyshka-dlya-ochistki-krysh-ot-snega/",
    "/uslugi/montazh-metallokonstrukciy/",
    "/uslugi/montazh-angara/",
    "/uslugi/razgruzka-konteynerov/",
    "/uslugi/ukladka-dorozhnyh-plit-avtokranom/",
    "/uslugi/avtovyshka-dlya-montazha-kondicionerov/",
    "/uslugi/ustanovka-bytovki/",
    "/uslugi/razgruzka-fur/",
    "/geo/odincovo/",
    "/geo/podolsk/",
    "/geo/podolsk/avtovyshki/",
    "/geo/balashiha/",
    "/geo/domodedovo/",
    "/geo/krasnogorsk/",
    "/geo/himki/",
    "/geo/mytishchi/",
    "/geo/pushkino/",
    "/geo/istra/",
    "/geo/vidnoe/",
    "/geo/dmitrov/",
    "/geo/kotelniki/",
    "/geo/sergiev-posad/",
    "/geo/noginsk/",
    "/geo/solnechnogorsk/",
    "/geo/chekhov/",
    "/geo/stupino/",
    "/geo/kolomna/",
    "/geo/zhukovskiy/",
    "/geo/volokolamsk/",
    "/geo/mozhaysk/",
    "/geo/serpuhov/",
    "/geo/kashira/",
    "/geo/elektrostal/",
    "/geo/pavlovskiy-posad/",
    "/geo/shchelkovo/",
    "/geo/korolev/",
    "/geo/lyubercy/",
    "/dlya-organizaciy/",
    "/blanki-zayavok/",
    "/geo/dolgoprudny/",
    "/geo/dolgoprudny/avtovyshki/",
    "/geo/lobnya/",
    "/geo/voskresensk/",
    "/geo/naro-fominsk/",
    "/geo/bronnitsy/",
    "/geo/taldom/",
    "/geo/egoryevsk/",
    "/geo/troitsk/",
    "/geo/zelenograd/",
    "/geo/klin/",
    "/geo/ruza/",
    "/geo/ramenskoe/",
    "/geo/reutov/",
    "/geo/reutov/avtokrany/",
    "/manipulyatory/",
    "/manipulyatory/3-tonn/",
    "/manipulyatory/5-tonn/",
    "/manipulyatory/7-tonn/",
    "/manipulyatory/8-tonn/",
    "/manipulyatory/10-tonn/",
    "/manipulyatory/12-tonn/",
    "/manipulyatory/15-tonn/",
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


def _git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=root, check=True, capture_output=True, encoding="utf-8"
    ).stdout


def _last_content_update(root: Path, path: Path, page_html: str) -> str:
    relative_path = path.as_posix()
    revisions = _git(root, "log", "--first-parent", "--format=%H%x09%cI", "HEAD", "--", relative_path)
    fingerprint = visible_hash(page_html)
    updated = None
    for revision in revisions.splitlines():
        commit, timestamp = revision.split("\t", 1)
        tree_entry = _git(root, "ls-tree", commit, "--", relative_path)
        if not tree_entry:
            break
        _, _, blob = tree_entry.split("\t", 1)[0].split()
        if visible_hash(_git(root, "cat-file", "blob", blob)) != fingerprint:
            break
        # Keep walking through administrative edits with the same visible content.
        updated = timestamp

    if updated is None:
        raise ValueError(f"Commit the current visible content of {relative_path} before generating the Atom feed")
    return datetime.fromisoformat(updated).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_feed(root: Path) -> bytes:
    """Return a complete Atom document without modifying any files."""
    sitemap = ET.parse(root / "sitemap.xml").getroot()
    tracked = {SITE + path for path in COMMERCIAL_PATHS}
    sitemap_urls = set()
    for entry in sitemap.findall(SITEMAP_NS + "url"):
        url = entry.findtext(SITEMAP_NS + "loc")
        if url in tracked:
            if url in sitemap_urls:
                raise ValueError(f"Duplicate commercial URL in sitemap.xml: {url}")
            lastmod = entry.findtext(SITEMAP_NS + "lastmod")
            if not lastmod:
                raise ValueError(f"Missing sitemap lastmod for {url}")
            date.fromisoformat(lastmod)
            sitemap_urls.add(url)

    missing = tracked.difference(sitemap_urls)
    if missing:
        raise ValueError(f"Commercial URLs missing from sitemap.xml: {', '.join(sorted(missing))}")

    pages = []
    for path in COMMERCIAL_PATHS:
        url = SITE + path
        relative_path = Path(path.strip("/")) / "index.html"
        page_html = (root / relative_path).read_text(encoding="utf-8")
        page = PageMetadata()
        page.feed(page_html)
        page.close()
        if page.canonicals != [(True, url)]:
            raise ValueError(f"Expected one self-canonical link in the HTML head for {url}")
        if len(page.titles) != 1 or not page.titles[0]:
            raise ValueError(f"Expected one non-empty title in the HTML head for {url}")
        pages.append((url, page.titles[0], _last_content_update(root, relative_path, page_html)))

    feed_url = f"{SITE}/{FEED_NAME}"
    feed = ET.Element("feed", {"xmlns": "http://www.w3.org/2005/Atom", "xml:lang": "ru"})
    ET.SubElement(feed, "id").text = feed_url
    ET.SubElement(feed, "title").text = FEED_TITLE
    ET.SubElement(feed, "updated").text = max(updated for _, _, updated in pages)
    ET.SubElement(feed, "link", rel="self", href=feed_url, type="application/atom+xml")
    ET.SubElement(feed, "link", rel="hub", href=HUB)
    ET.SubElement(ET.SubElement(feed, "author"), "name").text = "КРАН365"

    for url, title, updated in pages:
        entry = ET.SubElement(feed, "entry")
        ET.SubElement(entry, "id").text = url
        ET.SubElement(entry, "title").text = title
        ET.SubElement(entry, "updated").text = updated
        ET.SubElement(entry, "link", rel="alternate", href=url, type="text/html")

    ET.indent(feed)
    return ET.tostring(feed, encoding="utf-8", xml_declaration=True) + b"\n"


if __name__ == "__main__":
    repository = Path(__file__).resolve().parents[1]
    (repository / FEED_NAME).write_bytes(build_feed(repository))
