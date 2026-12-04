"""Writes <page>.ics next to every invitation page, from its INVITE block.

iPhone opens a real https .ics file with the "Add to Calendar" sheet; the
calendar button on each invitation links to the file of the same name.
Run before publishing (publish.sh does it).
"""
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "https://bekbolkalau.github.io/shaqyru/"
SKIP = {"index.html", "tizim.html"}


def field(block, name):
    m = re.search(rf'^\s*{name}: ("(?:[^"\\]|\\.)*")', block, re.M)
    return json.loads(m.group(1)) if m else ""


def esc(text):
    # RFC 5545 text escaping
    return text.replace("\\", "\\\\").replace(";", r"\;").replace(",", r"\,").replace("\n", r"\n")


def fold(line):
    # lines longer than 75 octets are folded with CRLF + space
    out, cur = [], b""
    for ch in line:
        b = ch.encode("utf-8")
        if len(cur) + len(b) > 74:
            out.append(cur.decode("utf-8"))
            cur = b""
        cur += b
    out.append(cur.decode("utf-8"))
    return "\r\n ".join(out)


written = 0
for page in sorted(HERE.glob("*.html")):
    if page.name in SKIP or page.name.startswith("_"):
        continue
    html = page.read_text(encoding="utf-8")
    m = re.search(r"const INVITE = \{[\s\S]*?\n\};", html)
    if not m:
        continue
    block = m.group(0)
    start = datetime.fromisoformat(field(block, "date")).astimezone(timezone.utc)
    end = start + timedelta(hours=5)
    stamp = lambda d: d.strftime("%Y%m%dT%H%M%SZ")
    names = " & ".join(n for n in (field(block, "name1"), field(block, "name2")) if n)
    summary = names + " — " + field(block, "kind")
    place = ", ".join(x for x in (field(block, "venue"), field(block, "address")) if x)
    lines = [
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//kuanyshqa.shaqyru//kk", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
        "BEGIN:VEVENT",
        f"UID:{page.stem}@kuanyshqa.shaqyru",
        f"DTSTAMP:{stamp(datetime.now(timezone.utc))}",
        f"DTSTART:{stamp(start)}",
        f"DTEND:{stamp(end)}",
        f"SUMMARY:{esc(summary)}",
        f"LOCATION:{esc(place)}",
        f"URL:{BASE}{page.name}",
        f"DESCRIPTION:{esc('Шақырту: ' + BASE + page.name)}",
        "BEGIN:VALARM", "TRIGGER:-P1D", "ACTION:DISPLAY", "DESCRIPTION:Ертең той!", "END:VALARM",
        "END:VEVENT", "END:VCALENDAR",
    ]
    page.with_suffix(".ics").write_bytes(("\r\n".join(fold(l) for l in lines) + "\r\n").encode("utf-8"))
    written += 1
print(f"{written} .ics файл жасалды")
