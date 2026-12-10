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
CI runs on Ubuntu: the tests on Python 3.9, 3.12 and 3.13, a demo rebuild that fails if
`docs/index.html` changes, and `tests/browser_check.mjs` in headless Chrome.

**Windows:** the `.sh` scripts need WSL or Git Bash. From PowerShell, run
`python -m unittest discover -s tests -v`, and for the browser check set
`$env:CHROME = "C:\Program Files\Google\Chrome\Application\chrome.exe"` and run
`node tests/browser_check.mjs docs/index.html`. The agent tests that create fake
binaries with a shebang currently fail on Windows
([#9](https://github.com/jaet32/rebobinado/issues/9)), and CI doesn't test Windows yet.
Rebuild the demo from WSL or Git Bash.

## Rules

- **No real data, ever.** Fixtures and example chats are always made up: no real
  exports, messages, names or phone numbers, in the repo or in issues.
- **No external dependencies**: Python standard library only, and the generated page
  loads nothing from the network.
- **One change per PR**, mergeable on its own when possible, with small commits. If it
  depends on another PR, say so in the description ("Depends on #N").
- **Tests** for any change to the parser, contacts, statistics, sample or rendering. A new
  export format comes with a made-up fixture in `tests/fixtures/` and its tests.
- **Rebuild the demo** with `sh examples/regenerar-demo.sh` and commit `docs/index.html`
  whenever you change something that affects the output: parser, contacts, statistics,
  sample, rendering, CSS, JS, or the example chat or humour.

## Privacy

The agent's model receives `instrucciones.md`, `stats.json` (numbers, the chat name,
people's names, top words and emojis) and `muestra.txt`: a trimmed sample of text
messages (60,000 characters max, 280 per message). Before that:

- authors exported as a phone number become "Contact 1", "Contact 2"… (`contacts.py`),
  also inside messages and mentions; name them with `--alias "Contact 1=Ann"`;
- long phone numbers, emails and links starting with `http://`, `https://` or `www.` are
  removed from the text with simple regular expressions (`sample.py`).

**Names and quotes do go through**, verbatim, and so can short numbers, bare links
(`example.com/sale`) or other personal data. So it's a trimmed sample without phone
numbers, emails or links, not an "anonymised" one. Report leaks privately, as described
in [SECURITY.md](SECURITY.md).

## New agents

Only agents **tested end to end** with the real CLI (launcher → valid `humor.json` →
page), with the narrowest permissions it allows. Test with `examples/chat-ejemplo.txt`
and include in the PR: the CLI version and exact command; that the run ends with a valid
`humor.json`; and that, with the same flags, it refuses to read or write outside the work
folder, run a command (`echo PRUEBA_SHELL`), browse the web or use MCP, and that user
settings or environment variables can't reopen what the command closes. Document what
can't be disabled. Add tests in `tests/test_agents.py` and a row in both READMEs.

## Humour

Affectionate and never hurtful. No health, deaths, hard politics about specific people
or intimate topics.

## Language and merging

Docs in Spanish, kept in sync with English: if you change `README.md` or
`CONTRIBUTING.md`, update `README.en.md` or `CONTRIBUTING.en.md` too. Code, comments and
commit messages in Spanish, like the rest of the repo. The maintainer merges PRs with
**squash and merge**; update your branch if `main` moves on.

By taking part you agree to the [code of conduct](CODE_OF_CONDUCT.md).
