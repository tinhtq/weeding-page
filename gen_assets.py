#!/usr/bin/env python3
"""Generates own placeholder assets: sample QR images, the .ics file and a soft
music-box loop (music.wav). Photos come from Unsplash (see CREDITS.md).
Re-run after editing EVENTS below."""
import math, os, random, struct, wave
ROOT = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(ROOT, "site", "img")
os.makedirs(IMG, exist_ok=True)

# ---- placeholder QR (deliberately not scannable) ----
random.seed(5)
INK = "#2b2d24"
for n in (1, 2):
    cells = "".join(f'<rect x="{x*8}" y="{y*8}" width="8" height="8"/>' for x in range(2, 22) for y in range(2, 22) if random.random() < .5)
    fin = "".join(f'<rect x="{x}" y="{y}" width="40" height="40" fill="none" stroke="{INK}" stroke-width="8"/><rect x="{x+14}" y="{y+14}" width="12" height="12"/>' for x, y in ((16, 16), (136, 16), (16, 136)))
    open(os.path.join(IMG, f"qr{n}.svg"), "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 192 192"><rect width="192" height="192" fill="#fff"/>'
        f'<g fill="{INK}" opacity=".16">{cells}</g><g fill="{INK}">{fin}</g>'
        f'<rect x="52" y="82" width="88" height="28" fill="#fff"/><text x="96" y="101" text-anchor="middle" font-family="sans-serif" font-size="12" letter-spacing="1" fill="{INK}">QR MẪU</text></svg>')

# ---- calendar file. PLACEHOLDER dates/venues: edit, then re-run ----
EVENTS = [
    ("vu-quy", "Lễ vu quy · Tinh & Partner", "20270515T080000", "20270515T093000", "[Địa chỉ nhà gái]"),
    ("thanh-hon", "Lễ thành hôn · Tinh & Partner", "20270515T100000", "20270515T113000", "[Địa chỉ nhà trai]"),
    ("tiec-cuoi", "Tiệc cưới · Tinh & Partner", "20270515T180000", "20270515T210000", "[Tên trung tâm tiệc cưới, địa chỉ]"),
]
lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//tinh-partner//wedding//VI", "CALSCALE:GREGORIAN",
         "BEGIN:VTIMEZONE", "TZID:Asia/Ho_Chi_Minh", "BEGIN:STANDARD", "DTSTART:19700101T000000",
         "TZOFFSETFROM:+0700", "TZOFFSETTO:+0700", "TZNAME:ICT", "END:STANDARD", "END:VTIMEZONE"]
for uid, title, s, e, loc in EVENTS:
    lines += ["BEGIN:VEVENT", f"UID:{uid}@tinh-partner-wedding", "DTSTAMP:20261130T000000Z",
              f"DTSTART;TZID=Asia/Ho_Chi_Minh:{s}", f"DTEND;TZID=Asia/Ho_Chi_Minh:{e}",
              f"SUMMARY:{title}", f"LOCATION:{loc.replace(',', chr(92) + ',')}", "END:VEVENT"]
lines.append("END:VCALENDAR")
open(os.path.join(ROOT, "site", "wedding.ics"), "w", newline="").write("\r\n".join(lines) + "\r\n")

# ---- music placeholder: a quiet music-box loop, own composition ----
SR = 22050
BPM = 66
beat = 60 / BPM
# I - vi - IV - V in D major, arpeggiated
prog = [[62, 66, 69, 74], [59, 62, 66, 71], [55, 59, 62, 67], [57, 61, 64, 69]]
melody = [78, 76, 74, 76, 74, 71, 69, 71, 74, 71, 67, 69, 73, 71, 69, 66]
notes = []
t = 0.0
for rep in range(2):
    for ci, ch in enumerate(prog):
        for k in range(8):
            notes.append((t + k * beat / 2, ch[[0, 1, 2, 3, 2, 1, 2, 3][k]], .16))
        for k in range(4):
            notes.append((t + k * beat, melody[ci * 4 + k] - (0 if rep == 0 else 12 * (k == 3)), .22))
        t += 4 * beat
dur = t + 2.5
buf = [0.0] * int(SR * dur)
for st, midi, amp in notes:
    f = 440 * 2 ** ((midi - 69) / 12)
    i0 = int(st * SR)
    n = int(2.4 * SR)
    for i in range(n):
        if i0 + i >= len(buf):
            break
        tt = i / SR
        env = math.exp(-tt * 2.6) * min(1, tt * 200)
        buf[i0 + i] += amp * env * (math.sin(2 * math.pi * f * tt) + .25 * math.sin(4 * math.pi * f * tt) + .08 * math.sin(6 * math.pi * f * tt))
# fold the tail into the start so the loop is seamless
L = int(SR * t)
for i in range(L, len(buf)):
    buf[i - L] += buf[i]
buf = buf[:L]
peak = max(abs(x) for x in buf) or 1
with wave.open(os.path.join(ROOT, "site", "music.wav"), "wb") as wv:
    wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR)
    wv.writeframes(b"".join(struct.pack("<h", int(x / peak * 0.5 * 32767)) for x in buf))
print("ok", round(t, 1), "s loop")
