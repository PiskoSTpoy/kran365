"""Produce the Google video sitemap from the dedicated watch pages only."""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

SITE = 'https://kran365.ru'
WATCH = '/video/arenda-avtokrana-25-tonn-na-dve-smeny/'
WATCH_LINK = f'<p><a href="{WATCH}">Видео о расчёте двух смен автокрана 25 т</a> · 36 секунд</p>'
FILE = 'video-sitemap.xml'


def build_video_sitemap(root: Path) -> bytes:
    base = ET.Element('urlset', {
        'xmlns': 'http://www.sitemaps.org/schemas/sitemap/0.9',
        'xmlns:video': 'http://www.google.com/schemas/sitemap-video/1.1',
    })
    for page in sorted((root / 'video').glob('*/index.html')):
        url = SITE + '/' + page.relative_to(root).parent.as_posix() + '/'
        html = page.read_text(encoding='utf-8')
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        data = [json.loads(block) for block in blocks]
        video, = [item for item in data if item.get('@type') == 'VideoObject']
        if video['url'] != url or f'rel="canonical" href="{url}"' not in html:
            raise ValueError(f'Wrong video URL in {page}')
        for field in ['contentUrl', 'thumbnailUrl']:
            asset = video[field]
            if not asset.startswith(SITE + '/assets/video/') or not (root / urlsplit(asset).path[1:]).is_file():
                raise ValueError(f'Invalid video resource {asset}')
        length = re.fullmatch(r'PT(\d+)S', video['duration'])
        if not length or not 1 <= int(length[1]) <= 28800:
            raise ValueError('Expected video duration in seconds')
        duration = int(length[1])
        chapters = video.get('hasPart', [])
        if chapters and duration < 30:
            raise ValueError(f'Google video clips require at least 30 seconds in {page}')
        previous_end = 0
        for chapter in chapters:
            start, end = chapter['startOffset'], chapter['endOffset']
            if not (previous_end <= start < end <= duration
                    and chapter['url'] == f'{url}?t={start}'
                    and f'href="?t={start}" data-start="{start}"' in html):
                raise ValueError(f'Invalid video chapter {chapter.get("name")} in {page}')
            previous_end = end
        entry = ET.SubElement(base, 'url')
        ET.SubElement(entry, 'loc').text = url
        media = ET.SubElement(entry, 'video:video')
        for key, value in [
            ('thumbnail_loc', video['thumbnailUrl']), ('title', video['name']),
            ('description', video['description']), ('content_loc', video['contentUrl']),
            ('duration', length[1]), ('publication_date', video['uploadDate']),
            ('family_friendly', 'yes' if video['isFamilyFriendly'] else 'no'),
        ]:
            ET.SubElement(media, 'video:' + key).text = value
    if not len(base):
        raise ValueError('Missing video pages')
    ET.indent(base, space='  ')
    return ET.tostring(base, encoding='utf-8', xml_declaration=True) + b'\n'


if __name__ == '__main__':
    directory = Path(__file__).resolve().parent.parent
    (directory / FILE).write_bytes(build_video_sitemap(directory))
