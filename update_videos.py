"""Rebuilds the video cards on index.html from the channel's public YouTube feed.
Run by GitHub Actions on a schedule. Uses YT_CHANNEL_ID (starts with UC) if set;
otherwise looks the ID up from the channel handle in YT_HANDLE (default @Line-Item)."""
import html, os, re, sys, urllib.request
import xml.etree.ElementTree as ET

CHANNEL_ID = os.environ.get("YT_CHANNEL_ID", "").strip()
HANDLE = os.environ.get("YT_HANDLE", "").strip() or "@Line-Item"
COUNT = int(os.environ.get("VIDEO_COUNT", "4"))
PAGE = os.environ.get("PAGE", "index.html")
UA = {"User-Agent": "Mozilla/5.0 (lineitem.tv video updater)", "Accept-Language": "en-US,en;q=0.8"}

def resolve_channel_id(handle):
    url = "https://www.youtube.com/" + handle.lstrip("/")
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        text = r.read().decode("utf-8", "replace")
    for pat in (r'feeds/videos\.xml\?channel_id=(UC[\w-]{22})', r'"externalId":"(UC[\w-]{22})"',
                r'itemprop="identifier" content="(UC[\w-]{22})"', r'"channelId":"(UC[\w-]{22})"'):
        m = re.search(pat, text)
        if m:
            return m.group(1)
    return ""

if not CHANNEL_ID and not os.environ.get("FEED_FILE"):
    try:
        CHANNEL_ID = resolve_channel_id(HANDLE)
    except Exception as exc:
        print(f"Could not look up {HANDLE}: {exc}")
    if not CHANNEL_ID:
        print("No channel ID found; leaving the page as it is")
        sys.exit(0)
    print(f"{HANDLE} -> {CHANNEL_ID}")

NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015",
      "media": "http://search.yahoo.com/mrss/"}

def load_feed():
    src = os.environ.get("FEED_FILE")
    if src:
        return open(src, "rb").read()
    url = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read()

root = ET.fromstring(load_feed())
cards = []
for e in root.findall("a:entry", NS)[:COUNT]:
    vid = e.findtext("yt:videoId", "", NS)
    title = html.escape(e.findtext("a:title", "", NS))
    date = e.findtext("a:published", "", NS)[:10]
    desc = e.findtext("media:group/media:description", "", NS).strip().split("\n")[0]
    desc = html.escape(desc[:110] + ("…" if len(desc) > 110 else ""))
    cards.append(f'''    <a class="vcard" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">
      <img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" loading="lazy">
      <div class="vbody"><h3>{title}</h3><p>{desc}</p><div class="meta mono"><span>{date}</span></div></div>
    </a>''')

if not cards:
    print("Feed had no videos yet; leaving the page as it is")
    sys.exit(0)

page = open(PAGE, encoding="utf-8").read()
new = re.sub(r"<!-- VIDEOS:START -->.*?<!-- VIDEOS:END -->",
             "<!-- VIDEOS:START -->\n" + "\n".join(cards) + "\n<!-- VIDEOS:END -->",
             page, flags=re.S)
if new != page:
    open(PAGE, "w", encoding="utf-8").write(new)
    print(f"Updated {len(cards)} video cards")
else:
    print("No change")
