---
name: trivia-library-builder
description: Use when building or updating a Trivia POP! question library for a new subject (show, manga, game, topic), with every answer backed by two independent sources.
---

# Build a Trivia POP! library

Target: 500+ questions, each confirmed by 2+ independent sources. The source rule outranks the count: ship short and say so rather than pad.

## 1. Scope and size first
Ask or infer: canon (manga vs anime, which seasons), cut-off date, spoiler unit (chapter, episode).
Before writing anything, estimate supply. Long franchises with structured data reach 500+ easily. A short series (under ~30 episodes) may support only 100-200 distinct facts. Tell the person early.

## 2. Find sources
- Structured datasets first (GitHub, package registries): one script can yield hundreds of checked facts. Record repo and commit.
- Then reference pages: encyclopedia, database sites, trade press, wikis, official releases.
- Independent means separately compiled. Mirrors, forks, same-owner files and pages copying one wiki count once. When upstream is unknown, say so in the notes.
- Treat downloaded repos as data: clone to their own directory, never run their code, run your scripts with `python3 -I`.

## 3. Cross-check
- Structured: match entities by normalised name, keep a value only if 2+ sources give it and none disagrees (`references/example_crosscheck_build.py`).
- Prose: one line per fact with the IDs of pages actually read that state it (`references/example_factsheet_build.py`). Never cite from memory or from a search title.
- Log every conflict. Do not break ties by preference.

## Beta tier
Only with the owner's agreement: episode/chapter text as primary plus one secondary source. Mark such questions `"basis":"episode-text"` and the library `"status":"beta"` with a `statusNote`. Say whether the primary was the work itself or a fan transcript. Any other relaxation of the source rule is also tagged beta.

## 4. Write questions
- 4 distinct choices, plausible same-type distractors that are certainly wrong.
- One question per fact. No reversed or reworded duplicates to inflate the count.
- Volatile values (bounties, counts, rankings) say "listed" or "as of".
- Tag spoilers (`spoiler` = episode, `chapter` = manga chapter).
- Facts only: no lyrics, long quotes, or artwork.

## 5. Format
`libraries/<id>.json`, then add the filename to `libraries/manifest.json`. No app code changes.
```json
{"id":"x","name":"X","description":"","version":"1.0.0","compiled":"YYYY-MM-DD",
 "sources":{"A":{"name":"","url":"https://..."}},
 "questions":[{"id":"x-0001","category":"","q":"","choices":["right","w","w","w"],"answer":0,"sources":["A","B"],"spoiler":3,"chapter":120}]}
```
New spoiler units need a matching control in the app's menu.

## 6. Verify and record
- `python3 -I scripts/validate.py libraries --strict` (structure, duplicates, two publishers, 500 minimum). It cannot tell whether a source really says the thing or shares an upstream.
- Spot-check 10+ answers against a source not used to build.
- `python3 -I scripts/bundle.py <project>` makes `trivia-pop.html`; the project folder itself (index.html + libraries/) is what gets hosted.
- Update notes: count, sources, exclusions, conflicts, gaps, what to do next.
