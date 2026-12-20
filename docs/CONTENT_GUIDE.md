# Dafter Quest — Content Guide

How the game's data files work, how to verify them, and how to update them safely.
All content is educational guidance, **not an official service**. Every quest screen
must show: "Educational guide. Not an official service. Confirm with the official
source before you go."

## Files

| File | Contents |
|---|---|
| `data/quests/q01_first_id.json` … `q08_electricity.json` | One quest each: intake questions, steps, mistakes, glossary terms, outcome, printable checklist |
| `data/bosses.json` | 10 paper-monster bosses, 3 questions each, one lesson each |
| `data/glossary.json` | 69 plain-English definitions of paperwork terms |
| `data/events.json` | 12 random twist events (power cut, rain, lunch break…) |
| `data/achievements.json` | 30 achievements |
| `data/npcs.json` | 20 NPC types with chatter lines (Munshi, Filey, clerks, queue people…) |
| `data/manifest.json` | Every data file + expected asset paths (plan Part C naming) |

## Quest schema

```json
{
  "id": "q02_passport", "title": "...", "tagline": "...",
  "district": "passport_plaza", "icon": "passport",
  "verifiedOn": "2026-12-20",
  "sources": ["<official source name> — verify before launch"],
  "intake": [{ "id": "type", "q": "...", "options": ["...", "..."] }],
  "steps": [{
    "id": "s1", "type": "documents|queue|counter|form|photo|payment|boss|twist|outcome",
    "where": "...", "title": "...", "body": "...", "tip": "...",
    "docs": [{ "id": "...", "label": "..." }],        // documents steps
    "decoys": ["wrong document labels"],               // documents steps
    "boss": "boss_challan",                            // boss steps
    "clerk": "patient|strict|chatty|sleepy",           // counter steps
    "choices": [{ "text": "...", "correct": true, "feedback": "..." }]
  }],
  "mistakes": ["..."], "glossary": ["challan", "..."],
  "outcome": { "stars": [60, 80, 95], "certificate": "cert_passport",
               "rank": ["Rookie Applicant", "Queue Survivor", "Paperwork Pilot", "Grand Munshi"] },
  "checklist": { "documents": ["..."], "steps": ["..."], "tips": ["..."] }
}
```

Rules the data follows (keep them when editing):

- 3–5 intake questions, 8–10 steps per quest, at least one `boss` step whose
  `boss` id exists in `bosses.json`.
- `documents` steps: 4–6 correct `docs` plus exactly 3 `decoys`.
- `counter` steps: 3 choices, exactly 1 with `"correct": true`.
- Warm, dry humor; laugh at the situation, never at clerks, applicants, or any group.
- Plain English; explain every local term (attested, challan, union council…) the
  first time, and make sure it exists in `glossary.json`.
- Dialog lines under ~18 words, tips under ~25 words. Every joke teaches something.

## Accuracy rules (non-negotiable)

1. **Verify every fact against the official source** for that service (the agency's
   own website or published guidelines) plus one reputable second source.
2. **Never state a fee, deadline, or document list as certain.** Fees are always
   "check the official site for the current amount"; times are honest typical
   ranges ("often a morning, sometimes more", "days to a few weeks").
3. **Prefer process over numbers** — order of steps, purpose of documents, common
   mistakes. Numbers change; process ages slowly.
4. Every quest carries `verifiedOn` and `sources`. Update both whenever you
   re-verify, and show "Verified on <date>" in the UI.
5. Note what varies by city, province, or situation (license and electricity
   requirements especially).
6. **No legal, medical, or financial advice.** Tax and business quests explain
   general steps and point to professionals and official sources.
7. **No shortcuts, bribery, or forged documents.** The Shortcut Guy exists only to
   teach players to refuse him.
8. **Privacy:** never ask for real ID numbers, addresses, or phone numbers.
9. All documents, emblems, and brands in art are fictional (Republic of Dafter,
   diagonal "SAMPLE" mark). No real government logos or security features.

## Sources to check per quest (before launch, then monthly)

| Quest | Official source to verify against |
|---|---|
| q01 First ID Card | National identity registration authority (NADRA) official website — first-card requirements, categories, fees |
| q02 Passport | Directorate General of Immigration & Passports official website — categories, challan/payment channels, photo rules |
| q03 Driving License | Your provincial traffic police / licensing authority official website — learner, test, medical, fees |
| q04 Newborn | Local union council / local government guidance — registration window, late fees, required papers |
| q05 Marriage | Local union council guidance — contract, witnesses, certificate, name-change process |
| q06 Tax Return | Federal Board of Revenue (FBR) official website / IRIS portal — NTN registration, forms, deadlines |
| q07 Business | SECP (companies) and provincial registrar of firms (partnerships/sole proprietors) official websites |
| q08 Electricity | Your local electricity distribution company (DISCO) official website — application, demand notice, timelines |

The `sources` field in each quest JSON names the source generically with
"— verify before launch". Replace it with the exact source name + URL once verified,
and set `verifiedOn` to the verification date.

## How to update

1. Edit the JSON file (keep the schema above; ids are referenced by game code —
   don't rename existing ids, add new ones).
2. Adding a quest = writing one new JSON file in `data/quests/` and adding its
   path to `data/manifest.json` under `data`. No code change needed.
3. Adding a boss/event/achievement/NPC/glossary term = appending one object to the
   matching file. Boss ids are referenced from quest steps.
4. Validate before committing:
   `python3 -c "import json,glob; [json.load(open(f)) for f in glob.glob('data/**/*.json', recursive=True)]; print('all JSON valid')"`
5. Re-verify facts monthly during the hackathon voting period; keep a
   "Report an error" link (email or form) in the game footer.
6. Asset paths in `manifest.json` follow the plan's Part C naming
   (`assets/city/<district>_base.webp`, `char_<id>_<anim>_<dir>.webp`, …).
   The loader should fall back to shapes/gradients for any missing asset.
