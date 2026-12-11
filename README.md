# Reading Room

[Reading Room](https://vaigotakuthescientist.github.io/reading-room/) is the home for The Retention Line, the AI Safety Atlas reading edition, *A Sequence of Questionable Significance*, a humorous science-fiction short story inspired by The Retention Line, and the interview transcript.

## The Retention Line

A quiet, mobile-friendly webnovel reader. Includes Volume I, *The Present That Never Was*, and Chapters 1–5 in the original Russian and English translation.

Features: comfortable serif typography, paper and night themes, adjustable text size and reading width, volume/chapter contents and previous/next chapter navigation. English/Russian links switch between the original Russian text and the English translation of that source. Display preferences stay on the reader's device. No analytics, external fonts or runtime dependencies. The complete chapter remains readable without JavaScript.

## Translation continuity

Before adding or translating chapters, read [TRANSLATION.md](TRANSLATION.md) and [GLOSSARY.md](GLOSSARY.md). They document the published names, technical terms, style, and review workflow. [AGENTS.md](AGENTS.md) directs future editing agents to consult and maintain them. These maintainer documents contain spoilers through Chapter 5 and are not part of the reader interface.

## Add a chapter

1. Create a UTF-8 Markdown file in `chapters/`, for example `volume-1-chapter-2.md`.
2. Add the original Russian text as `chapters/volume-1-chapter-2.ru.md`, preserving its wording and paragraph breaks. Translate it into English for the `.md` file above.
3. Separate paragraphs with a blank line. Use `*italics*` and `**bold**`. The simple renderer supports these inline styles and paragraphs; do not include a title in the chapter file.
4. Add its entry to the relevant `chapters` array in `book.json`:

```json
{
  "number": 2,
  "title": "Your chapter title",
  "title_ru": "Название главы",
  "slug": "volume-1-chapter-2",
  "file": "chapters/volume-1-chapter-2.md",
  "file_ru": "chapters/volume-1-chapter-2.ru.md"
}
```

Commit the changes to `main`. The included GitHub Actions workflow builds and publishes automatically once Pages is enabled. Contents and chapter navigation update automatically. The novel opens on the first chapter at `retention-line/` within Reading Room.

For another volume, add an object to `volumes` with `number`, `title`, `title_ru`, and a `chapters` array. Both language versions are required; the build stops if one is missing rather than silently showing the wrong language.

## Run locally

```sh
python3 build.py
python3 -m http.server 8000 --directory docs
```

Open http://localhost:8000 to preview the novel and companion readings.

## Publish on GitHub Pages

1. Create a GitHub repository and upload this project, including `.github/workflows/pages.yml`.
2. In **Settings → Pages → Build and deployment → Source**, choose **GitHub Actions**.
3. Push to `main` or run **Actions → Publish reader → Run workflow**.

### AI Safety Atlas

The same workflow checks out the pinned [upstream Atlas](https://github.com/markov-root/atlas), applies [the reading edition patch](reading-room/atlas.patch), and builds it for the `atlas/` address. The patch and the homepage live in this repository. To edit the Atlas, apply the patch to a checkout of the upstream commit named in the workflow, edit that checkout, and regenerate the diff against the upstream commit. Node.js and pnpm are only needed for the Atlas build.

## Files

- `book.json`: volume and chapter titles, order and source file locations.
- `chapters/`: chapter prose.
- `assets/`: reader appearance and preferences.
- `build.py`: static HTML generator.
- `docs/`: generated website, also usable directly without a build server.

No license is granted for the novel text by this repository.

The Russian chapter text is copied verbatim from the original Google Docs, including its paragraph structure. The English version is a literary translation checked against that original. Russian files are rendered as plain text; only English files use the minimal Markdown formatting.
