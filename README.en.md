# Rebobinado

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="brand/logos/horizontal-color-dark.svg">
    <img src="brand/logos/horizontal-color-light.svg" alt="Rebobinado" width="320">
  </picture>
</p>

**Your group chat's year, told with humour.** Rebobinado ("rewound" in Spanish) turns an
exported WhatsApp group chat into a web page of vertical stories, like the ones music apps
show at the end of the year: one story for the group and one for each person, with their
numbers, their character, their quote of the year and their awards.

Statistics are computed on your computer. For the humour, a terminal AI agent (Claude
Code, Codex, OpenCode…) reads **only a limited sample** of messages.

[Versión en español](README.md) · [Demo with a made-up chat](https://jaet32.github.io/rebobinado/)

<p align="center">
  <img src="docs/img/demo.gif" alt="Demo animation: home page with one card per person, and the group's stories" width="300">
</p>

<p align="center">
  <img src="docs/img/historias.jpg" alt="Five sample cards: year cover, theme of the year, busiest day, receipt of the year and relationship status">
</p>

The demo and the bundled example are in Spanish; pages for English chats come out in
English (`"lang": "en"`).

## 1. Export the chat

On your phone, in the group you want:

- **Android**: open the group → ⋮ menu → **More** → **Export chat** → **Without media**.
- **iPhone**: open the group → tap the group name at the top → **Export chat** → **Without media**.

Send the file to your computer. The `.zip` works as is, and so does the `.txt` inside it.
Android and iOS exports in Spanish and English are supported.

No phone handy? You can also export from [WhatsApp Web](docs/export-whatsapp-web.md)
in your browser (doc in Spanish); the downloaded `.zip` works the same way.

## 2. Make your Rebobinado

There are two ways. Both do the same thing and share the agent instructions
([`instrucciones.md`](.claude/skills/rebobinado/instrucciones.md), in Spanish; the agent
writes in the chat's language).

### Option A: local launcher (any agent)

You need Python 3.9+ and at least one terminal agent installed.

```bash
git clone https://github.com/jaet32/rebobinado.git
cd rebobinado
./rebobinado ~/Downloads/"WhatsApp Chat with The Crew.zip"
```

The launcher:

1. Computes the statistics locally and prints a summary.
2. Detects which agents are installed and lets you pick one (or pass `--agent claude`).
3. Tells you how many messages and characters will go through that agent's model and
   asks for confirmation (`--yes` to skip).
4. Runs the agent non-interactively, with minimal permissions, to write `humor.json`;
   if it has errors, it asks the agent to fix them (up to twice).
5. Builds `rebobinado-YEAR/rebobinado-YEAR.html` and opens it in your browser.

Useful options:

| Option | What for |
| --- | --- |
| `--agent claude\|codex\|opencode\|agy` | Choose the agent without asking |
| `--yes` | Don't ask before sending the sample |
| `--year 2025` | Another year (default: the year of the last message) |
| `--merge "Ann R=Ann"` | Merge two names (repeatable) |
| `--alias "Contact 1=Ann"` | Name a contact that only has a phone number (repeatable; see below) |
| `--exclude "Name"` | Leave someone out (repeatable) |
| `--budget 30000` | Maximum sample size in characters (default 60,000) |
| `--no-agent` | No AI: statistics and automatic texts only |
| `--list-agents` | Show installed agents |

**Unnamed contacts.** If someone in the group isn't in your contacts, WhatsApp exports
their phone number as their name. Rebobinado replaces it with «Contact 1», «Contact 2»…
(«Contacto» in Spanish chats; ordered by number of messages, also when the number shows
up inside a message or in a mention) before writing `stats.json` and `muestra.txt`, so the
number never reaches the model or the page. It tells you how many there are at the start.
To show their name instead:

```bash
./rebobinado chat.zip --alias "Contact 1=Ann" --alias "Contact 2=Gus"
```

You can also use the alias with `--exclude "Contact 2"`. With the skill, just tell Claude
(«Contact 1 is Ann») and it will rerun the step with `--alias`.

#### Supported agents

| Agent | Binary | How it runs | Status |
| --- | --- | --- | --- |
| Claude Code | `claude` | `claude -p … --restricted --tools Read,Write,Edit --permission-mode acceptEdits`: no shell or web, file tools confined to the work folder | Tested end to end |
| Codex CLI | `codex` | `codex exec --sandbox read-only … -o answer -`: no file access; gets stats and sample on stdin and answers with the JSON | Tested end to end |
| OpenCode | `opencode` | `opencode run --dir …` with permissions via `OPENCODE_CONFIG_CONTENT`: edits yes; shell, web and outside folders no | Tested end to end |
| Antigravity CLI | `agy` | `agy --settings '{…deny…}' --output-format text -p "<prompt>"`: file, command and MCP tools denied for that session only; gets stats and sample in the prompt and answers with the JSON | Tested end to end |
| GitHub Copilot CLI | `copilot` | `copilot` with the prompt on stdin and the answer on stdout: shell, files, web and memory explicitly denied (`--deny-tool`, which wins over any persisted permission), built-in MCPs off, no custom instructions or plugins, and inherited permissions neutralized; gets stats and sample in the prompt and answers with the JSON | Tested end to end with CLI 1.0.123-2 (stdin and `--deny-tool` verified on that version) |

Only agents tested end to end are listed. If you use another one, open an issue or a PR
with the test.

> Codex and Antigravity run in "inline mode": they don't touch files. Codex, because its
> Linux sandbox (bubblewrap) doesn't work on a default Ubuntu 24.04. Antigravity, because
> its per-folder rules can't be combined with a blanket deny. Antigravity gets the prompt
> as an argument: if it doesn't fit (Linux caps each argument at 128 KiB), the launcher
> shrinks the sample. Its web search can't be turned off in settings; the prompt asks it
> not to use it.

### Option B: Claude Code skill

If you open Claude Code **inside this repository**, the skill is already available
(`.claude/skills/rebobinado/`). To use it anywhere, install it for your user:

```bash
./install.sh          # copies the skill to ~/.claude/skills/rebobinado
./install.sh --link   # or a symlink that updates with git pull
./install.sh --uninstall
```

Or copy `.claude/skills/rebobinado` into `~/.claude/skills/` by hand. Then, in Claude Code:

> Make me the rebobinado of this chat: ~/Downloads/WhatsApp Chat with The Crew.zip

The skill computes the statistics, asks whether to merge or rename anyone, **asks for
permission before reading any message**, writes the humour, validates and builds the page.
If you say no, it builds a statistics-only page.

### Option C: by hand, with any assistant

```bash
S=.claude/skills/rebobinado/scripts/rebobinado.py
python3 $S prepare chat.zip --out out       # stats.json + muestra.txt (the sample)
# Give your assistant out/stats.json, out/muestra.txt and
# .claude/skills/rebobinado/instrucciones.md, and save its answer as out/humor.json
python3 $S validate --out out
python3 $S build --out out                  # out/rebobinado-YEAR.html
```

## What you get

A single HTML file (about 60-100 KB) with no dependencies and no network access: CSS and
JS are inlined. A home page with a card for the group's story and one per person. Each
story has its own link (`page.html#group`, `page.html#ann`).

- **Group story**: total messages, theme of the year, top topics, the busiest days and
  what happened, rhythm by month, hour and weekday, receipt of the year (media, laughs,
  star emoji, streaks), top writers, quotes of the year, group awards and a summary.
- **Each person's story**: their character, messages and rank, what they talk about,
  their quote of the year, their peak hour (and whether they open the day or write in the
  small hours), "relationship status with…", their receipt, highlights and their award.

Tap right to go forward, left to go back, and hold to pause. Keyboard: ← →, space, Esc.
`prefers-reduced-motion` is respected.

The footer reads "Made with ♥ Rebobinado" next to avatars of the chat participants
(initials, no external resources). The app name is the hyperlink and carries the official
horizontal brand lockup (the multicolor «R» + name from [`brand/`](brand/), embedded
inline); the repository name is no longer shown. Change the link with
`--credit-url https://…` or the `REBOBINADO_URL` environment variable.
Use a different logo instead of the lockup (with the name written beside it) via
`--logo logo.svg` (clean SVG, no `<script>`).
The full visual identity (palette, typography, tokens) lives in [`DESIGN.md`](DESIGN.md).

Here is how the footer looks now, with real screenshots from the demo:

<table>
  <tr>
    <td align="center" width="33%"><img src="docs/img/footer/footer-antes.png" alt="Footer before" width="240"></td>
    <td align="center" width="33%"><img src="docs/img/footer/footer-despues.png" alt="Redesigned footer with participant avatars" width="240"></td>
    <td align="center" width="33%"><img src="docs/img/footer/footer-despues-marca.png" alt="Footer with the brand lockup" width="240"></td>
  </tr>
  <tr>
    <td align="center"><sub>Before</sub></td>
    <td align="center"><sub>Redesign: participant avatars</sub></td>
    <td align="center"><sub>With the brand kit: linked official lockup</sub></td>
  </tr>
</table>

The rest of the page is unchanged (the cover is identical) and in the player only the
«.made» footer changes, now carrying the lockup:

<table>
  <tr>
    <td align="center" width="50%"><img src="docs/img/reproductor-antes.png" alt="Player before the brand kit" width="200"></td>
    <td align="center" width="50%"><img src="docs/img/reproductor-despues.png" alt="Player with the brand kit" width="200"></td>
  </tr>
  <tr>
    <td align="center"><sub>Player: before</sub></td>
    <td align="center"><sub>Player: with the brand kit</sub></td>
  </tr>
</table>

Full cover screenshot: [docs/img/portada.png](docs/img/portada.png).

## Privacy

- **Analysis is local.** Parsing, statistics and the page are produced by Python on your
  machine. Nothing is uploaded to any Rebobinado server (there isn't one).
- **Only the sample goes through the model.** The agent reads `stats.json` (numbers and
  frequent words) and `muestra.txt`: at most ~60,000 characters, with phone numbers,
  emails and links removed (authors that are just a number become «Contact 1», «Contact 2»…), and no media or deleted messages. That text is sent to your
  chosen agent's AI provider, under its terms. You can review `muestra.txt` before
  confirming, shrink it with `--budget`, or skip AI entirely (`--no-agent`).
- **The agent never sees the original chat.** It runs in the work folder with the
  narrowest permissions its CLI allows (see the agents table).
- **The page loads nothing from outside** (no fonts, scripts or analytics) and is marked
  `noindex`. It does contain the group's quotes: share it only with the group.

The agent instructions ask for affectionate humour and **forbid** health, deaths,
intimate topics, serious conflicts and hard politics about specific people. It's still
AI: **read the page before sharing it**.

## Why Python (with no dependencies)

Python 3 ships with macOS and nearly every Linux distribution, and its standard library
has everything needed: `zipfile`, `re`, `datetime`, `json`, `argparse`, `unittest` and
`webbrowser`. Nothing to install (no `pip`, no `npm`), the skill can be copied as is, and
the code that touches your messages is short and easy to audit. Node is only used,
optionally, for the headless Chrome check.

## Limitations

- WhatsApp text exports only (not backups or other apps).
- Tested formats: Android and iOS, Spanish and English, 12 h and 24 h. Other languages
  may work (dates are parsed from numbers), but system notices and omitted media are only
  recognised in Spanish and English.
- If every date in the chat is ambiguous (day and month ≤ 12), the order is inferred from
  the sequence; in rare cases day and month could be swapped.
- WhatsApp may cap very long exports; only what was exported is analysed.
- The page uses system fonts so it loads nothing external; typography varies a little
  between devices.
- Humour depends on the model and the sample; in huge chats the sample is a small part of
  the year. It can get things wrong: review it.
- People WhatsApp exports as a phone number show up as «Contact 1», «Contact 2»… unless
  you use `--alias` or the agent gives them a `display_name`.

## Development

```bash
tests/run.sh                                 # Python tests + headless Chrome check
python3 -m unittest discover -s tests        # Python only
node tests/browser_check.mjs docs/index.html --shots /tmp/shots   # Node ≥ 22 + Chrome
examples/regenerar-demo.sh                   # rebuilds the made-up chat and docs/index.html
```

## License

[MIT](LICENSE) © 2026 Jon Andoni Ezquerra.

Rebobinado is an independent project, not affiliated with WhatsApp, Meta or any music
platform.
