# James Games

Small games that run in the browser.

- `state-outline-quiz/`: name a US state (or its capital) from its outline
- `country-outline-quiz/`: name a country (or its capital) from its outline, about 165 UN member countries
- `codecrack/`: a Mastermind-style code-breaking game, six colors and ten tries
- `trivia-pop/`: multiple-choice fan trivia with drop-in subject libraries

Each game is a single self-contained `index.html`, except Trivia POP!, which loads its libraries from `trivia-pop/libraries/`. Outline data comes from US Census boundaries (via us-atlas) and Natural Earth (via world-atlas), simplified.

Live site: https://jamesejia.github.io/James-Games/
