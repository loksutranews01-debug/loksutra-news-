import json, re, urllib.request, urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

# (सेक्शन, खोज शब्द)
SECTIONS = [
    ("शाहजहांपुर", "शाहजहांपुर"),
    ("उत्तर प्रदेश", "उत्तर प्रदेश खबर"),
    ("दिल्ली", "दिल्ली खबर"),
    ("बिहार", "बिहार खबर"),
    ("महाराष्ट्र", "महाराष्ट्र खबर"),
    ("हरियाणा", "हरियाणा खबर"),
    ("देश", "भारत देश की ताज़ा खबर"),
    ("दुनिया", "दुनिया अंतरराष्ट्रीय खबर"),
    ("जॉब्स", "सरकारी नौकरी भर्ती"),
]
PER_SECTION = 12

def fetch(query):
    url = "https://news.google.com/rss/search?q=%s&hl=hi&gl=IN&ceid=IN:hi" % urllib.parse.quote(query)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return ET.fromstring(r.read())

def main():
    items, seen = [], set()
    for name, query in SECTIONS:
        try:
            root = fetch(query)
        except Exception as e:
            print("skip", name, e)
            continue
        count = 0
        for it in root.iter("item"):
            title = (it.findtext("title") or "").strip()
            link = (it.findtext("link") or "").strip()
            src = (it.findtext("source") or "").strip()
            if src and title.endswith(" - " + src):
                title = title[: -len(src) - 3]
            if not title or not link or link in seen:
                continue
            seen.add(link)
            try:
                when = parsedate_to_datetime(it.findtext("pubDate")).astimezone(timezone.utc).isoformat()
            except Exception:
                when = ""
            items.append({"section": name, "title": title, "source": src or "स्रोत", "link": link, "time": when})
            count += 1
            if count >= PER_SECTION:
                break
    if not items:
        raise SystemExit("कोई खबर नहीं मिली; पुरानी news.json रखी गई")
    data = {"updated": datetime.now(timezone.utc).isoformat(), "items": items}
    with open("news.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(len(items), "खबरें सेव हुईं")

main()
