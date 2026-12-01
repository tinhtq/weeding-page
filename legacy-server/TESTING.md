# Testing

## Run (VPS `ubuntu@52.23.248.95`, dir `~/wedding-landing`)
```
sudo systemctl status wedding-landing     # python3 server.py, port 8081
sudo systemctl restart wedding-landing
curl -I http://52.23.248.95:8081/         # works from outside too
python3.11 qa.py                          # headless Chromium; writes shots/<width>-<section>.png
python3 gen_assets.py                     # regenerates QR samples, wedding.ics, music.wav
```
Files: `site/` static, `server.py` (static + API), `data/rsvp.jsonl`, `data/wishes.jsonl`.
API: `POST /api/rsvp`, `GET|POST /api/wishes`. Max 5 POSTs per minute per IP and route (429 after), body ≤ 4 KB, honeypot field `website`.

`qa.py` checks 390/768/1440 for horizontal overflow, console errors, HTTP ≥ 400 and broken images, then at 390 tests the EN toggle, lightbox (open, next), RSVP empty and valid, guestbook post, `?to=` greeting and the music toggle. It deletes its own `QA Test` records at the end.

## What a QA pass should check
1. 390px first: hero fills the screen, names readable over the photo, countdown ticks, no sideways scroll.
2. Every section matches the order in `DESIGN.md`; images load; lightbox opens, swipes, closes with Esc.
3. VI/EN switches every visible string; choice survives reload.
4. RSVP and guestbook: empty submit shows an error and focuses the field; valid submit shows thanks and writes a line to `data/*.jsonl`; a new wish appears at the top of the wall; HTML in a wish is shown as text.
5. "Thêm vào lịch" downloads `wedding.ics` with three events; it imports into Google/Apple Calendar.
6. Music does not start by itself; one tap starts it, another stops it.
7. Share preview: `og:title`, `og:description`, `og:image` (`/img/og.jpg`, 1200x630) present. Facebook Sharing Debugger can check it once a domain exists.
8. Keyboard: skip link appears on first Tab, focus ring visible, dialog traps focus.
9. Known gaps: Google Map shows a placeholder location (Hanoi); QR codes are samples and do not scan; the map iframe did not render in headless Chromium screenshots within the wait time; Lighthouse not run (no Node on the VPS).
