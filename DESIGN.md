# Design (round 2)

Round 1 was rejected as "not a wedding site", and the follow-up feedback called it "phèn" (cheap). This round aims for an editorial, magazine-style invitation, the level of the Awwwards-listed wedding sites and Joy/Zola premium themes in `REFERENCES.md`.

## Rules we hold to
- Three colours only: ivory `#f4efe6` (with `#ebe4d7` for alternate bands), olive ink `#2b2d24`, and one muted clay accent `#9c6b55`, used for small labels, the ampersand and placeholder underlines.
- One serif (Cormorant Garamond) for names, headings, times and form inputs. One clean sans (Be Vietnam Pro, Vietnamese diacritics) for body and tracked labels. Italic Cormorant replaces script fonts: there is no script typeface at all.
- No hearts, no glitter, no clip-art florals, no red/gold, no emoji, no drop shadows, no rounded cards. Hairline 1px rules, double-rule frame on the invitation card only.
- Real photography leads: full-bleed hero, full-bleed parallax interlude, masonry album, full-bleed thank-you. Sample photos are from Unsplash (see `CREDITS.md`) and are replaced with the couple's own photos.
- Motion is slow and quiet: hero photo settles from 108% over 9s, sections fade up over 1.4s once, the interlude moves with a light parallax. All of it is off under `prefers-reduced-motion`.

## Structure (Vietnamese wedding site order)
1. Hero: full-screen photo (mobile) or split photo + framed type panel (desktop), "Save the date", names, date, venue, live countdown, optional `?to=Tên khách` personal greeting.
2. Invitation: Nhà trai / Nhà gái with parents' names, "Trân trọng kính mời" card, groom and bride, solar and lunar date.
3. Chuyện tình yêu: three chapters, alternating image and text on desktop.
4. Interlude photo with one line of copy.
5. Album ảnh cưới: 10-photo CSS-columns masonry, native `<dialog>` lightbox with arrows, swipe and keyboard.
6. Thời gian & địa điểm: Lễ vu quy, Lễ thành hôn, Tiệc cưới, `wedding.ics` download, Google Map embed, directions button, dress code.
7. RSVP: attend yes/no, number of guests, side, dietary, note. Stored server-side.
8. Hộp mừng cưới: two accounts with QR and copy-number button.
9. Sổ lưu bút: wishes wall, persisted server-side and shown newest first.
10. Thank-you footer over a dark photo.

Floating controls: VI/EN toggle and music button top-right. Music is off by default and only starts on tap. A pill nav appears at the bottom once the hero scrolls away (thumb reach on phones).

## Self-critique per section ("would a design-savvy couple share this?")
| Section | Verdict | Fixed during iteration |
|---|---|---|
| Hero 390 | Yes. Photo carries it, type is quiet | Darker bottom gradient so names stay readable |
| Hero 1440 | Yes after change | Full-bleed version put names across faces; switched to split layout with a framed type panel |
| Invitation | Yes, reads like a printed card | None |
| Story | Yes | Even rows now mirror the column ratio |
| Album | Yes | None; columns end unevenly, which is normal for masonry |
| Events | Yes once the map loads | Map placeholder box with "loading" text instead of an empty grey block |
| RSVP | Yes | Old-style figure "1" looked like "ı"; set lining numerals |
| Gift | Acceptable, QR is a sample | None |
| Guestbook | Yes | Wishes are rendered as text (HTML is not interpreted) |
| Thank you | Yes | None |
| Global | | Skip link was showing in captures; now hidden until focused |
