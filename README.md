# Randokone

A fact-based candidate finder for the Finnish parliamentary election on 18 April 2027.

Ordinary voting advice applications ("vaalikone") match voters to candidates by what candidates promise. Randokone ignores promises. It lets a voter filter the candidates of their electoral district by facts that can be checked from public sources, and then, true to its name, draws one at random from whoever is left.

## Principles

- Facts only. No opinions, scores, rankings or recommendations.
- Every fact carries its source.
- Unknown is shown as unknown, never as a flaw.
- The data, the code and the full change history are public.
- Corrections require evidence and an independent review.

## Status

Early build. The documentation in `docs/` is the specification. It is written in Finnish, because the contributors, the candidates and the voters are Finnish.

What exists so far: the data schema and vocabulary, a validator for person files, the party-line calculation, importers for Parliament's open data (MPs and plenary votes) and for the official candidate register and results (parliamentary elections 2011 to 2023), the build step that produces the site's data, and the CI workflow. The site itself is not built yet.

| Document | Contents |
| --- | --- |
| `docs/01-visio-ja-rajaus.md` | Vision, scope, non-goals |
| `docs/02-tietomalli.md` | Data model: persons, claims, sources |
| `docs/03-tietolahteet.md` | Data sources and import rules |
| `docs/04-suodattimet-ja-arvonta.md` | Filters, the random draw, user interface |
| `docs/05-toimituksellinen-linja.md` | Editorial policy and privacy |
| `docs/06-osallistuminen.md` | Contributing, corrections, review |
| `docs/07-arkkitehtuuri.md` | Architecture and repository layout |
| `docs/08-aikataulu.md` | Schedule to election day |
| `docs/09-rakennettu-aineisto.md` | Format of the built data the site reads |
| `docs/10-lakien-kuvaukset.md` | Plain-language lines for laws: rules and approval |
| `docs/PAATOKSET.md` | Decision log: decided, proposed, open |

## Development

Requires Python 3.12 or later.

```
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

ruff check .
pytest
python -m tyokalut.validoi
python -m rakennus.rakenna
```

| Directory | Contents |
| --- | --- |
| `skeema/` | JSON Schema for person files and the closed vocabulary |
| `data/` | Person files, raw source data, imported datasets |
| `tuonti/` | Importers, one per source |
| `laskenta/` | Derived facts: party-line deviation, education levels |
| `rakennus/` | Build step: person files and calculations into JSON for the site |
| `tyokalut/` | Validator and other tooling |
| `sivusto/` | The site |
| `testit/` | Tests and fictional fixtures |

See `CONTRIBUTING.md` for how to report an error or propose a change.

## Licence

Copyright (C) 2026 Mika Kortelainen and Randokone contributors.

- Code: AGPL-3.0
- Data curated by this project: CC BY 4.0
- Imported data keeps the licence of its original source.

## Independence

Randokone is a private, non-commercial project. It takes no funding from parties, candidates or campaign organisations and carries no advertising.
