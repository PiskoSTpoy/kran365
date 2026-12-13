"""Verify the published commercial pages against this checkout.

Run python tools/check_published.py from the checkout used for a deployment.
HTTP 200 alone can mask an empty response. Compare the actual response bodies
and retain cache details for failed requests. There are no automatic retries.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit

import requests

from commercial_updates import COMMERCIAL_PATHS, FEED_NAME, SITE


ROOT = Path(__file__).resolve().parents[1]
PATHS = (*COMMERCIAL_PATHS, "/robots.txt", "/sitemap.xml", "/" + FEED_NAME)


def verify(path, response, expected):
    headers = response.headers
    actual = response.content
    if response.status_code != 200:
        return f"HTTP {response.status_code}"
    if not actual.strip():
        return "empty response"
    if "noindex" in headers.get("X-Robots-Tag", "").lower() and path.endswith("/"):
        return "X-Robots-Tag noindex"
    if actual.replace(b"\r\n", b"\n") != expected.replace(b"\r\n", b"\n"):
        return f"content mismatch ({len(actual)} bytes received, {len(expected)} local)"
    return None


def check(path):
    filename = path[1:] + ("index.html" if path.endswith("/") else "")
    try:
        expected = (ROOT / filename).read_bytes()
        with requests.get(SITE + path, timeout=(8, 25), allow_redirects=False) as response:
            issue = verify(path, response, expected)
            if issue:
                details = " ".join(
                    f"{key}={response.headers[key]}" for key in
                    ("ETag", "Age", "X-Cache", "X-Served-By", "Last-Modified")
                    if key in response.headers
                )
                return f"{path} {issue} {details}".strip()
    except (OSError, requests.RequestException) as exc:
        return f"{path} {exc}"
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", help="Optional paths from the commercial feed or its supporting files")
    args = parser.parse_args()
    paths = list(dict.fromkeys(args.paths or PATHS))
    for path in paths:
        if path not in PATHS or urlsplit(path).netloc:
            parser.error(f"unknown path {path}")
    failed = 0
    with ThreadPoolExecutor(max_workers=4) as pool:
        for issue in pool.map(check, paths):
            if issue:
                failed += 1
                print(issue, flush=True)
    print(f"Matched {len(paths) - failed}/{len(paths)} published files")
    return int(failed > 0)


if __name__ == "__main__":
    raise SystemExit(main())
