#!/usr/bin/env python3
"""Build both reader languages using only Python's standard library."""
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'docs'
book = json.loads((ROOT / 'book.json').read_text())
OUT.mkdir(exist_ok=True)
shutil.copytree(ROOT / 'assets', OUT / 'assets', dirs_exist_ok=True)
(OUT / '.nojekyll').touch()

UI = {
    'en': dict(contents='Contents', skip='Skip to reading', controls='Reader controls', settings='Reading settings', colour='Page colour', system='System', paper='Paper', night='Night', size='Text size', width='Text width', full='Full width', language='Language', volume='Volume', chapter='Chapter', minutes='minute read', previous='Previous chapter', next='Next chapter', first='First chapter', caught='You’re all caught up.', navigation='Chapter navigation', back='Back to contents'),
    'ru': dict(contents='Оглавление', skip='Перейти к чтению', controls='Настройки чтения', settings='Настройки чтения', colour='Цвет страницы', system='Как в системе', paper='Бумага', night='Ночь', size='Размер текста', width='Ширина текста', full='Во всю ширину', language='Язык', volume='Том', chapter='Глава', minutes='мин. чтения', previous='Предыдущая глава', next='Следующая глава', first='Первая глава', caught='Вы прочитали всё, что опубликовано.', navigation='Навигация по главам', back='К оглавлению'),
}

def esc(value):
    return html.escape(str(value), quote=True)

def inline(text):
    text = esc(text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    return re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<em>\1</em>', text)

def prose(text, lang):
    # The Russian source is verbatim text, not Markdown; preserve literal symbols.
    render = esc if lang == 'ru' else inline
    return '\n'.join(f'<p>{render(p)}</p>' for p in re.split(r'\n\s*\n', text.strip()))

def localized(record, key, lang):
    return record[key + ('_ru' if lang == 'ru' else '')]

def url(slug, lang):
    return f'{slug}{".ru" if lang == "ru" else ""}.html'

chapters = [(v, c) for v in book['volumes'] for c in v['chapters']]
assert chapters, 'Add at least one chapter to book.json.'
assert len({c['slug'] for _, c in chapters}) == len(chapters), 'Chapter slugs must be unique.'
for _, c in chapters:
    assert re.fullmatch(r'[a-z0-9-]+', c['slug']), 'Use lowercase letters, digits and hyphens in slugs.'

def shell(title, body, description, lang, slug, *, standalone=False):
    u = UI[lang]
    book_title = localized(book, 'title', lang)
    room_title = 'Читальный зал' if lang == 'ru' else 'Reading Room'
    site_title = room_title if standalone else book_title
    contents_link = (
        f'<a href="{url("contents", lang)}">{u["contents"]}</a>'
        if not standalone and slug != 'contents' else ''
    )
    footer = '' if standalone else f'<footer class="site-footer">{esc(book_title)}</footer>'
    languages = ''.join(f'<a href="{url(slug, code)}" lang="{code}" hreflang="{code}"{chr(32) + "aria-current=\"true\"" if code == lang else ""}>{label}</a>' for code, label in [('en', 'EN'), ('ru', 'Русский')])
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="description" content="{esc(description)}">
<title>{esc(title)} · {esc(site_title)}</title>
<link rel="alternate" hreflang="en" href="{url(slug, 'en')}">
<link rel="alternate" hreflang="ru" href="{url(slug, 'ru')}">
<link rel="icon" type="image/svg+xml" href="assets/favicon.svg">
<script src="assets/preferences.js"></script>
<link rel="stylesheet" href="assets/style.css">
<script src="assets/reader.js" defer></script>
</head>
<body>
<a class="skip" href="#main">{u['skip']}</a>
<header class="site-header">
<a class="wordmark" href="{url('index', lang)}">{esc(site_title)}</a>
<nav class="tools" aria-label="{u['controls']}">
{contents_link}
<span class="language-switch" role="group" aria-label="{u['language']}">{languages}</span>
<details class="settings">
<summary aria-label="{u['settings']}">Aa</summary>
<div class="settings-panel">
<p class="settings-title">{u['settings']}</p>
<label for="theme">{u['colour']}</label>
<select id="theme"><option value="system">{u['system']}</option><option value="light">{u['paper']}</option><option value="dark">{u['night']}</option></select>
<label for="size">{u['size']} <output id="size-label" for="size">21 px</output></label>
<input type="range" id="size" min="17" max="28" step="1" value="21">
<label for="width">{u['width']} <output id="width-label" for="width">660 px</output></label>
<input type="range" id="width" min="660" max="1500" step="60" value="660" data-full-label="{u['full']}">
</div>
</details>
</nav>
</header>
{body}
{footer}
</body>
</html>'''

for lang, u in UI.items():
    book_title = localized(book, 'title', lang)
    for i, (volume, chapter) in enumerate(chapters):
        text = (ROOT / localized(chapter, 'file', lang)).read_text()
        title = localized(chapter, 'title', lang)
        volume_title = localized(volume, 'title', lang)
        minutes = max(1, round(len(text.split()) / 220))
        previous_url = url(chapters[i - 1][1]['slug'], lang) if i else None
        next_url = url(chapters[i + 1][1]['slug'], lang) if i + 1 < len(chapters) else None
        previous = f'<a href="{previous_url}" rel="prev">← {u["previous"]}</a>' if previous_url else f'<span>{u["first"]}</span>'
        following = f'<a href="{next_url}" rel="next">{u["next"]} →</a>' if next_url else f'<span>{u["caught"]}</span>'
        arrows = []
        if previous_url:
            arrows.append(f'<a href="{previous_url}" rel="prev" aria-label="{u["previous"]}" title="{u["previous"]}">←</a>')
        if next_url:
            arrows.append(f'<a href="{next_url}" rel="next" aria-label="{u["next"]}" title="{u["next"]}">→</a>')
        arrow_nav = f'<nav class="chapter-arrows" aria-label="{u["navigation"]}">{"".join(arrows)}</nav>' if arrows else ''
        body = f'''<main id="main" class="reading" tabindex="-1">
<header class="chapter-heading">
<div class="chapter-heading-row">
<div>
<p class="eyebrow">{u['volume']} {esc(volume['number'])}</p>
<p class="volume-title">{esc(volume_title)}</p>
</div>
{arrow_nav}
</div>
<p class="chapter-number">{u['chapter']} {esc(chapter['number'])}</p>
<h1>{esc(title)}</h1>
<p class="reading-time">{minutes} {u['minutes']}</p>
</header>
<article aria-label="{u['chapter']} {esc(chapter['number'])}: {esc(title)}" class="prose">
{prose(text, lang)}
</article>
<div class="end-mark" aria-hidden="true">◇</div>
<nav class="chapter-nav" aria-label="{u['navigation']}">{previous}{following}</nav>
<a class="back-contents" href="{url('contents', lang)}">{u['back']}</a>
</main>'''
        description = f"{book_title} — {u['volume']} {volume['number']}: {volume_title}. {u['chapter']} {chapter['number']}: {title}."
        (OUT / url(chapter['slug'], lang)).write_text(shell(title, body, description, lang, chapter['slug']))
        if i == 0:
            (OUT / url('index', lang)).write_text(shell(title, body, description, lang, 'index'))
    sections = []
    for v in book['volumes']:
        links = ''.join(f'<li><a href="{url(c["slug"], lang)}"><span class="toc-number">{esc(str(c["number"]).zfill(2))}</span><span>{esc(localized(c, "title", lang))}</span><span aria-hidden="true">→</span></a></li>' for c in v['chapters'])
        sections.append(f'<section class="volume"><p class="eyebrow">{u["volume"]} {esc(v["number"])}</p><h2>{esc(localized(v, "title", lang))}</h2><ol class="chapter-list">{links}</ol></section>')
    related_story_label = 'Рассказы, вдохновлённые «Линией Ретенции»' if lang == 'ru' else 'Stories inspired by The Retention Line'
    related_story_title = 'Последовательность Сомнительной Значимости' if lang == 'ru' else 'A Sequence of Questionable Significance'
    sections.append(f'<section class="volume"><h2>{esc(related_story_label)}</h2><ul class="chapter-list"><li><a href="{url("questionable-sequence", lang)}"><span class="toc-number" aria-hidden="true">◇</span><span>{esc(related_story_title)}</span><span aria-hidden="true">→</span></a></li></ul></section>')
    transcript_title = 'Nate Soares — интервью об ИИ' if lang == 'ru' else 'Nate Soares — AI safety interview'
    transcript_label = 'Интервью и транскрипты' if lang == 'ru' else 'Interviews & transcripts'
    t = dict(
        room='В читальный зал' if lang == 'ru' else 'Back to Reading Room',
        search='Поиск по тексту' if lang == 'ru' else 'Find in transcript',
        next='Следующее' if lang == 'ru' else 'Next match',
        source='Источники' if lang == 'ru' else 'Sources',
        chapters='Главы интервью' if lang == 'ru' else 'Interview chapters',
        english='Английский · 30 ноября 2026 · 2 ч 03 мин' if lang == 'ru' else 'English · 30 November 2026 · 2 hr 03 min',
    )
    transcript = json.loads((ROOT / 'assets' / 'nate-soares-transcript.json').read_text(encoding='utf-8'))
    toc = []
    dialogue = []
    for j, section in enumerate(transcript['chapters']):
        anchor = f'interview-part-{j+1}'
        toc.append(f'<li><a href="#{anchor}"><span class="toc-number">{esc(section["start"])}</span><span>{esc(section["title"])}</span><span aria-hidden="true">↓</span></a></li>')
        dialogue.append(f'<section class="interview-part" id="{anchor}"><p class="eyebrow">{esc(section["start"])} – {esc(section["end"])}</p><h2>{esc(section["title"])}</h2>')
        end = transcript['chapters'][j+1]['turn'] if j+1 < len(transcript['chapters']) else len(transcript['turns'])
        for k in range(section['turn'], end):
            turn = transcript['turns'][k]
            seconds = 0
            for part in turn['time'].split(':'):
                seconds = seconds * 60 + int(part)
            dialogue.append(f'<div class="interview-turn" id="turn-{k}"><div class="turn-meta"><strong>{esc(turn["speaker"])}</strong><a href="https://www.youtube.com/watch?v=RYn8d5hmKgw&amp;t={seconds}s" target="_blank" rel="noopener noreferrer">{esc(turn["time"])}</a></div><p class="turn-text">{esc(turn["text"])}</p></div>')
        dialogue.append('</section>')
    body = f'''<main id="main" class="reading" tabindex="-1">
<header class="chapter-heading">
<p class="eyebrow">{esc(transcript_label)}</p>
<p class="volume-title">The Diary Of A CEO · Steven Bartlett</p>
<h1>{esc(transcript_title)}</h1>
<p class="reading-time">{esc(t['english'])} · 115 min read</p>
</header>
<style>
.transcript-controls {{font:14px/1.6 system-ui,sans-serif;margin:0 0 42px}}
.transcript-controls details {{border:1px solid var(--line);border-radius:8px;padding:14px;margin-bottom:16px}}
.transcript-controls summary {{cursor:pointer;font-weight:600}}
.transcript-controls input[type="search"] {{display:block;width:100%;margin:12px 0;padding:12px;border:1px solid var(--line);border-radius:5px;background:var(--panel);color:var(--ink);font:inherit}}
.transcript-controls button {{border:1px solid var(--line);background:var(--panel);color:var(--ink);padding:9px 13px;border-radius:5px;cursor:pointer;margin:0 8px 0 0}}
.transcript-controls .chapter-list {{margin-top:12px}}
.transcript-controls .chapter-list a {{padding:12px 0;gap:14px}}
.interview-part {{margin:0 0 50px;scroll-margin-top:24px}}
.interview-part h2 {{font-size:clamp(23px,3vw,30px);line-height:1.35;font-weight:400;margin:8px 0 32px;padding-bottom:18px;border-bottom:1px solid var(--line)}}
.interview-turn {{margin:0 0 28px;scroll-margin-top:24px}}
.turn-meta {{display:flex;align-items:baseline;gap:12px;font:13px/1.5 system-ui,sans-serif;color:var(--accent);margin-bottom:7px}}
.turn-meta a {{font-size:12px;color:var(--muted);text-decoration:none}}
.turn-meta a:hover {{text-decoration:underline}}
#transcript-text mark {{background:var(--accent);color:var(--paper)}}
@media print {{.transcript-controls{{display:none}}}}
</style>
<section class="transcript-controls">
<details>
<summary>{esc(t['source'])}</summary>
<p><a href="https://www.youtube.com/watch?v=RYn8d5hmKgw">Original interview</a> · <a href="https://ulisten.ai/channels/diary-of-a-ceo/he-turned-down-200-million-to-warn-you-they-hid-the-60-page_RYn8d5hmKgw/transcript">uListen transcript</a></p>
<p>Text from the supplied PDF. English transcript; not independently fact-checked.</p>
</details>
<details id="transcript-chapters">
<summary>{esc(t['chapters'])} · {len(transcript['chapters'])}</summary>
<ol class="chapter-list">{"".join(toc)}</ol>
</details>
<div id="transcript-find" hidden>
<label for="transcript-query">{esc(t['search'])}</label>
<input type="search" id="transcript-query">
<button id="transcript-next" type="button" disabled>{esc(t['next'])}</button>
<span id="transcript-count" aria-live="polite"></span>
</div>
</section>
<article class="prose" id="transcript-text" aria-label="{esc(transcript_title)}" lang="en" tabindex="-1">{"".join(dialogue)}</article>
<div class="end-mark" aria-hidden="true">◇</div>
<a class="back-contents" data-room-home href="index.html">{esc(t['room'])}</a>
<script src="assets/transcript.js" defer></script>
</main>'''
    (OUT / url('nate-soares-interview', lang)).write_text(shell(transcript_title, body, transcript_title, lang, 'nate-soares-interview', standalone=True))
    (OUT / url('contents', lang)).write_text(shell(u['contents'], f'<main id="main" class="reading contents" tabindex="-1"><p class="eyebrow">{esc(book_title)}</p><h1>{u["contents"]}</h1>{"".join(sections)}</main>', f'{u["contents"]} — {book_title}', lang, 'contents'))
print(f'Built {len(chapters)} chapter(s) in English and Russian in {OUT}')
