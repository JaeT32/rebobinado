# Contributing

Thanks for helping out! Issues and PRs are welcome in English or Spanish. This is a short
version; the full guide is [CONTRIBUTING.md](CONTRIBUTING.md), in Spanish.

## Setup and tests

You only need **Python 3.9+**. There are no dependencies.

```bash
python3 -m unittest discover -s tests -v   # Python tests
sh tests/run.sh                            # tests + headless Chrome check, if available
```

The browser check needs Node 22+ and Chrome or Chromium (or `CHROME=/path/to/binary`).
CI runs the tests on Python 3.9, 3.12 and 3.13, rebuilds the demo and fails if
`docs/index.html` changes, and runs `tests/browser_check.mjs` in headless Chrome.
On Windows the agent tests currently fail (see [#9](https://github.com/jaet32/rebobinado/issues/9)).

## Rules

- **No real data, ever.** Fixtures and example chats are always made up: no real
  exports, messages, names or phone numbers, in the repo or in issues.
- **No external dependencies**: Python standard library only, and the generated page
  loads nothing from the network.
- **One change per PR**, small commits.
- **Tests** for any change to the parser, statistics, sample or rendering. A new export
  format comes with a made-up fixture in `tests/fixtures/` and its tests.
- **If you touch CSS, JS or rendering**, run `sh examples/regenerar-demo.sh` and commit
  the regenerated `docs/index.html`.

## Privacy

The agent's model receives `instrucciones.md`, `stats.json` (numbers, the chat name,
people's names, top words and emojis) and `muestra.txt`: a trimmed sample of text
messages (60,000 characters max, 280 per message) with phone numbers, emails and links
removed from the text. **Names and quotes do go through**, verbatim, and so does a phone
number used as an author name unless it's merged with `--merge`. So don't call it
"anonymised". Report leaks privately, as described in [SECURITY.md](SECURITY.md).

## New agents

Only agents **tested end to end** with the real CLI (launcher → valid `humor.json` →
page). In the PR, give the CLI version and exact command, the narrowest permissions it
allows, what you checked it can't do, and add tests in `tests/test_agents.py`.

## Humour

Affectionate and never hurtful. No health, deaths, hard politics about specific people
or intimate topics.

## Language and merging

Docs in Spanish, with the English README updated when the Spanish one changes. Code,
comments and commit messages in Spanish, like the rest of the repo. The maintainer
merges PRs with **squash and merge**.

By taking part you agree to the [code of conduct](CODE_OF_CONDUCT.md).
