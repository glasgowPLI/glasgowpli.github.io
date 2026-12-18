"""Download the public Glasgow Systems RSS feed before Hugo renders the site."""
from datetime import date
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import urljoin, urlsplit
import xml.etree.ElementTree as ET

FEED = "https://samoa.dcs.gla.ac.uk/events/rest/Feed/rss/27"
OUTPUT = Path("data/seminars.json")


class PlainText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def plain(value):
    parser = PlainText()
    parser.feed(value or "")
    parser.close()
    return " ".join(" ".join(parser.parts).split())


def parse_feed(xml):
    channel = ET.fromstring(xml).find("channel")
    if channel is None:
        raise ValueError("Expected an RSS channel")
    for item in channel.findall("item"):
        title = plain(item.findtext("title"))
        link = (item.findtext("link") or "").strip()
        url = urljoin(FEED, link)
        if not title or not link or urlsplit(url).scheme not in ("https", "http"):
            raise ValueError("Missing seminar title or invalid event link")
        description = plain(item.findtext("description"))
        details = description.partition("/ Description:")[0].strip()
        yield {"title": title, "details": details[:300], "url": url}


def main():
    OUTPUT.parent.mkdir(exist_ok=True)
    try:
        xml = subprocess.check_output([
            "curl", "--fail", "--silent", "--show-error", "--location",
            "--max-time", "15", "--max-filesize", "3000000", FEED,
        ])
        talks = list(parse_feed(xml))
    except (OSError, subprocess.CalledProcessError, ET.ParseError, ValueError) as exc:
        print(f"Seminar feed unavailable, displaying calendar links only ({exc})", file=sys.stderr)
        OUTPUT.unlink(missing_ok=True)
        return
    OUTPUT.write_text(json.dumps({"checked": date.today().isoformat(), "talks": talks}))
    print(f"Fetched {len(talks)} upcoming seminars")


if __name__ == "__main__":
    main()
