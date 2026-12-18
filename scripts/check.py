"""Build in a clean directory and check the files that GitHub Pages would serve."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import unquote, urljoin, urlsplit


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links = []
        self.ids = []
        self.tags = Counter()
        self.expected = None
        self.entries = []
        self.errors = []
        self.redirect = False
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        self.tags[tag] += 1
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if "data-entries" in attrs:
            self.expected = int(attrs["data-entries"])
        if tag == "article":
            self.entries.append((attrs.get("class"), attrs.get("data-entry") or attrs.get("id")))
        if tag == "img" and "alt" not in attrs:
            self.errors.append("image without alt attribute")
        if tag in ("a", "link"):
            self.links.append(attrs.get("href"))
        if tag in ("img", "script"):
            self.links.append(attrs.get("src"))
        if tag == "meta" and attrs.get("http-equiv") == "refresh":
            self.redirect = True
            self.links.append(attrs["content"].partition("url=")[2])


def probe(url):
    response = subprocess.run([
        "curl", "-sSL", "--max-time", "18", "--output", "/dev/null",
        "--write-out", "%{http_code}", url
    ], text=True, capture_output=True)
    return response.stdout if not response.returncode else response.stderr.strip()


def check(root, online):
    pages = {p.relative_to(root).as_posix(): Page(p) for p in root.rglob("*.html")}
    errors = []
    external = set()
    local = set()
    for name in ["index.html", "404.html", "student-projects/index.html", "join-us/index.html",
                 "seminars/index.html", "people/index.html", "publications/index.html",
                 "teaching/index.html", "news/index.html", "projects/index.html"]:
        if name not in pages:
            errors.append(f"missing {name}")
    for name, page in pages.items():
        if not page.redirect and (page.tags["h1"] != 1 or page.tags["main"] != 1):
            page.errors.append("expected one main and one h1")
        if len(page.ids) != len(set(page.ids)):
            page.errors.append("duplicate id")
        if name == "join-us/index.html" and not any((x or "").startswith("mailto:") for x in page.links):
            page.errors.append("missing contact email")
        for link in page.links:
            if not link or not link.strip() or link == "#":
                page.errors.append("empty link")
                continue
            if link.startswith("mailto:"):
                if not re.fullmatch(r"mailto:[^@\s]+@[^@\s]+\.[^@\s]+", link):
                    page.errors.append(f"invalid email {link}")
                continue
            url = urlsplit(urljoin("https://glasgowpli.github.io/" + name, link))
            if url.scheme not in ("https", "http") or not url.hostname:
                page.errors.append(f"unexpected URL {link}")
                continue
            if url.hostname != "glasgowpli.github.io":
                external.add(url._replace(fragment="").geturl())
                continue
            target = unquote(url.path).lstrip("/")
            if (root / target).is_dir():
                target = (Path(target) / "index.html").as_posix()
            local.add((target, url.fragment))
            if not (root / target).is_file():
                page.errors.append(f"missing target {link}")
            elif url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
                page.errors.append(f"missing anchor {link}")
        errors.extend(f"{name}: {message}" for message in page.errors)

    # Compare each list with its source count, including the archives built from annual files.
    for section in ("news", "publications", "projects", "teaching", "people"):
        archive = pages.get(f"{section}/index.html")
        if not archive:
            continue
        ids = [key for _, key in archive.entries]
        if archive.expected != len(ids):
            errors.append(f"{section}: rendered {len(ids)} of {archive.expected} entries")
        for key in ids:
            if not key or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key):
                errors.append(f"{section}: use a lower-case, hyphenated identifier instead of {key!r}")
        preview = {"news": "news-item", "publications": "paper", "projects": "project"}.get(section)
        if preview and "index.html" in pages:
            shown = [key for kind, key in pages["index.html"].entries if kind == preview]
            if shown != ids[:3]:
                errors.append(f"{section}: homepage entries differ from the start of the archive")

    print(f"Checked {len(pages)} HTML files and {len(local)} distinct local targets.")
    if online:
        with ThreadPoolExecutor(max_workers=5) as pool:
            urls = sorted(external)
            for url, result in zip(urls, pool.map(probe, urls)):
                print(result, url)
                if result != "200":
                    errors.append(f"review external response {result} for {url}")
        print(f"Checked {len(urls)} distinct external URLs.")
    if errors:
        raise SystemExit("\n".join(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--external", action="store_true", help="also request public links using curl")
    parser.add_argument("--output", type=Path, help="retain the build in an empty directory")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        target = args.output or Path(tmp)
        if target.exists() and any(target.iterdir()):
            raise SystemExit(f"{target} is not empty. Omit --output for a temporary build.")
        subprocess.run(["hugo", "--minify", "--printPathWarnings", "--panicOnWarning", "--destination", str(target)], check=True)
        check(target, args.external)
