# Dafter Quest: The Paperwork Pilot

**Paperwork, conquered.**

An animated isometric Paperwork City that turns Pakistan's paperwork errands
(first ID card, passport, driving license, newborn and marriage registration,
first tax return, business registration, electricity connection) into guided
quests, with a personal printable checklist and a stamped Completion
Certificate at the end.

Built by Aijaz Shaikh. ("Dafter" comes from *daftar*, the Urdu word for an office.)

> Educational guide only — not an official service. Always confirm
> requirements, fees and timings with the official source before you go.
> All characters, offices and documents in the game are fictional; sample
> documents are marked SAMPLE.

## Run it

The game is one page with no backend. Because quest content loads from JSON,
serve the folder over HTTP rather than opening the file directly:

```bash
cd DafterQuest
python3 -m http.server 8000
# open http://localhost:8000
```

Or publish the folder as-is on GitHub Pages / any static host.

Add `?debug=1` to the URL for an FPS / agent / state panel.

## What's inside

```text
index.html            the complete game (HTML, CSS, vanilla JS, Canvas 2D)
data/
  quests/             8 quest JSON files (intake, steps, bosses, checklists)
  glossary.json       plain-English explanations of paperwork terms
  bosses.json         10 paper-monster boss encounters
  events.json         twist events (power cut, system down, rain, ...)
  achievements.json   30 achievements
  npcs.json           guide, clerks and queue characters
  manifest.json       every data + asset path
assets/
  brand/              master city key art, logo, favicon, OG image
  city/               8 isometric district scenes + walkable masks
  interiors/          waiting halls, counter room, photo booth, copy shop
  characters/         Munshi + Filey key art, NPC sprites + walk sheets,
                      player avatars, 10 boss portraits
  props/              fans, token machine, stamps, copier, chairs, rickshaw...
  ui/                 panels, buttons, icons, quest cards, stamps, documents
  audio/              music loops, ambience beds, sound effects
tools/
  generate_assets.py  regenerates the procedural asset pack + audio
docs/
  BUILD_PLAN.md       the complete original build plan (Parts A–D)
  CONTENT_GUIDE.md    accuracy/verification rules for quest content
```

## How it plays

1. Pick a life event, answer 3–5 intake questions.
2. Watch your route draw itself across Paperwork City.
3. Walk the stops: gather documents (dodge the decoys), take a token and
   queue with a living crowd, talk to clerks, fill forms, photo/biometrics,
   pay, and fight paper-monster bosses that teach the common mistakes.
4. Survive twist events — power cuts, "system is down", lunch break, rain.
5. Finish with stars, a stamped certificate (PNG), and a printable personal
   checklist (PNG). Progress saves in a passport code + localStorage.

## Editing content

Quests are data, not code: edit `data/quests/*.json` to change steps,
documents, dialogs and checklists. Every fee is "check the official site";
every quest carries `verifiedOn` and `sources` — re-verify against the
official source before launch and monthly after (see `docs/CONTENT_GUIDE.md`).

## Credits

Design and build: Aijaz Shaikh. Key art and procedural assets generated for
this project; music and sound synthesized in `tools/generate_assets.py`.
All characters, offices and documents are fictional.
