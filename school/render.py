"""Превращает блоки контента в безопасный HTML."""

import re

from django.utils.html import escape
from django.utils.safestring import mark_safe

LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")


def _link(match):
    label, url = match.group(1), match.group(2)
    if not (url.startswith("/") or url.startswith("http://") or url.startswith("https://") or url.startswith("#")):
        return label
    return f'<a href="{url}">{label}</a>'


def inline(text):
    """Мини-разметка: `код`, **жирный**, [ссылка](/url)."""
    text = str(text)
    parts = text.split("`")
    out = []
    for index, part in enumerate(parts):
        if index % 2 == 1:
            out.append(f"<code>{escape(part)}</code>")
            continue
        chunk = escape(part).replace("\n", " ")
        chunk = LINK_RE.sub(_link, chunk)
        chunk = BOLD_RE.sub(r"<strong>\1</strong>", chunk)
        out.append(chunk)
    return mark_safe("".join(out))


def _code_block(block):
    lang = block.get("lang") or "python"
    hljs_lang = {"text": "plaintext", "console": "plaintext"}.get(lang, lang)
    title = inline(block.get("title")) if block.get("title") else ""
    head = (
        '<div class="code-head">'
        f'<span class="code-title">{title or lang}</span>'
        '<button type="button" class="code-copy" data-copy aria-label="Скопировать код">копировать</button>'
        "</div>"
    )
    return (
        f'<figure class="code-block">{head}'
        f'<pre><code class="language-{escape(hljs_lang)}">{escape(block.get("code", ""))}</code></pre>'
        "</figure>"
    )


def _note(block):
    tone = block.get("tone", "info")
    titles = {
        "info": "Справка",
        "tip": "Совет",
        "warn": "Важно",
        "danger": "Ошибка",
        "good": "Хорошая практика",
    }
    icons = {"info": "i", "tip": "★", "warn": "!", "danger": "×", "good": "✓"}
    title = block.get("title") or titles.get(tone, "Справка")
    return (
        f'<aside class="note note-{escape(tone)}">'
        f'<span class="note-icon" aria-hidden="true">{icons.get(tone, "i")}</span>'
        f'<div class="note-body"><p class="note-title">{inline(title)}</p>'
        f'<p>{inline(block.get("text", ""))}</p></div></aside>'
    )


def _table(block):
    head = "".join(f"<th>{inline(cell)}</th>" for cell in block.get("head", []))
    body = "".join(
        "<tr>" + "".join(f"<td>{inline(cell)}</td>" for cell in row) + "</tr>"
        for row in block.get("rows", [])
    )
    caption = f'<caption>{inline(block["title"])}</caption>' if block.get("title") else ""
    return (
        '<div class="table-wrap"><table class="content-table">'
        f"{caption}<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"
    )


def render_theory(blocks):
    """Возвращает (html, оглавление)."""
    parts = []
    toc = []
    section = 0
    for index, block in enumerate(blocks):
        kind = block.get("type")
        if kind == "h":
            section += 1
            anchor = f"sec-{index}"
            toc.append({"id": anchor, "text": block.get("text", ""), "num": f"{section:02d}"})
            parts.append(
                f'<h2 id="{anchor}" class="section-title">'
                f'<span class="section-num">{section:02d}</span>'
                f'<span>{inline(block.get("text", ""))}</span></h2>'
            )
        elif kind == "p":
            parts.append(f'<p class="prose">{inline(block.get("text", ""))}</p>')
        elif kind == "code":
            parts.append(_code_block(block))
        elif kind == "note":
            parts.append(_note(block))
        elif kind == "ul":
            items = "".join(f"<li>{inline(item)}</li>" for item in block.get("items", []))
            parts.append(f'<ul class="prose-list">{items}</ul>')
        elif kind == "ol":
            items = "".join(f"<li>{inline(item)}</li>" for item in block.get("items", []))
            parts.append(f'<ol class="prose-list prose-ordered">{items}</ol>')
        elif kind == "table":
            parts.append(_table(block))
        elif kind == "quote":
            author = f'<cite>{inline(block["author"])}</cite>' if block.get("author") else ""
            parts.append(f'<blockquote class="prose-quote">{inline(block.get("text", ""))}{author}</blockquote>')
    return mark_safe("\n".join(parts)), toc
