# Trivia POP! working notes (2026-12-30)

## Status
| Library | Questions | Target 500 |
|---|---|---|
| One Piece (manga) | 1231 | met |
| The Amazing Digital Circus (BETA) | 106 | short by 394 |

## Decisions (assumed, change if wrong)
- Static site, no server or build framework; one JSON file per subject plus manifest.json.
- Multiple choice, 4 options. Rounds draw evenly across categories.
- One Piece means manga canon (chapter numbers; no anime episode questions).
- A source rule that fails means the question is left out.

## What "independent" means here, and its limits
- Two different publishers/projects give the same value. It does NOT prove they researched it separately: fan datasets and articles often draw on the same wiki or databooks.
- One Piece facts come from GitHub datasets (repos and commits are listed in the library file), not from the manga itself. 3 facts were spot-checked against other web pages and agreed (Cracker bounty and debut chapter, Sengoku's origin).
- Digital Circus facts come from web pages read on 2026-12-30, some through stored copies and summarised by the fetch tool. No episode was watched or transcribed.
- Wording of choices and questions is machine-assisted; no human has reviewed all of them.

## One Piece method
Matched characters by normalised English name; kept a value only when 2+ datasets had it and none disagreed. 52 disagreements excluded (see one-piece-build-report.md). Chapter titles kept only on exact match after removing case, punctuation and "the" (271 of 1145 shared chapters).
Heights, bounties and similar can be out of date in both sources at once.
Chapter spoiler guard filters by first appearance (or title chapter); Devil Fruit type questions have no chapter and are hidden when the guard is on.

## Why Digital Circus is short
Nine main episodes plus one Sideshow episode. Multiple sources agree mostly on titles, dates, cast, character basics and headline plot. Scene-level detail usually appears in one wiki only.
Excluded examples: episode 2 release date (May 3 vs May 4, time zones); ages (TV Tropes only); Spudsy's; Abel; Caine's zero votes.
Ways to close the gap: (a) watch/transcript the episodes and use the episode itself as primary source plus one secondary; (b) allow a labelled "primary source" tier; (c) accept a smaller library.

## Sourcing obstacles
This workspace could reach GitHub and package registries only. Fandom, Wikipedia, Hugging Face and api-onepiece.com were blocked from scripts; a web reader tool reached some pages one at a time.

## Next
- Fill the Circus library (options above).
- Human spot check of a random 50 per library.
- Check the live GitHub Pages copy (james-games/trivia-pop/).
- Third library, using the skill, as its first real test.

## Update: episode-text tier (beta)
Owner's decision: use the episodes as primary source plus one secondary, and tag such libraries beta.
The episodes were not watched: Claude in Chrome was not connected. "Episode text" means fan transcripts, excerpts or quoted dialogue.
Most transcript pages failed to load (episode 3 loaded in full), so only 13 questions were added. Some rest on search excerpts, not the whole page.
Next: retry with Claude in Chrome on the official YouTube captions, or supply transcript files; then each episode can be mined in full.

## SolarBalls - Earth and Space (2026-12-30)
- 382 questions, 9 categories, 0 validator errors. Short of the 500 target by 118; not padded. Not tagged beta.
- Numbers: Celestia, Stellarium and nasa-data-scraper catalogs, kept only when 2+ agree. All likely draw on JPL/IAU data upstream, so agreement is weaker evidence than it looks.
- Period, era and eon ages: ICS chart data and Earth@Home. Epoch and Precambrian-period ages left out (no independent second source).
- Prose: tools/sources/solarballs_facts.psv. Many pages were read as search-result excerpts, not in full. Some secondary sources are small study sites of unknown upstream.
- Theme only: no questions depend on the show.
- Spot check: 30 sampled answers reviewed by eye for plausibility; NOT checked against an unused source.
- Rebuild: python3 -I tools/build_solarballs.py <datasets dir> libraries
- Next: replace the weaker study-site sources; add ecosystem, climate and small-body questions.
