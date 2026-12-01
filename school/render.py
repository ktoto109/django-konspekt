"""Превращает блоки контента в HTML."""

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
    parts = str(text).split("`")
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
    title = block.get("title", "")
    caption = f'<div class="code-title">{inline(title)}</div>' if title else ""
    return (
        f'<figure class="code-block">{caption}'
        f'<pre><code class="language-{escape(block.get("lang", "python"))}">'
        f'{escape(block.get("code", ""))}</code></pre></figure>'
    )


def _note(block):
    tone = block.get("tone", "info")
    titles = {
        "info": "Справка",
        "tip": "Совет",
        "warn": "Важно",
        "danger": "Ошибка",
        "good": "Практика",
    }
    title = block.get("title") or titles.get(tone, "Справка")
    return (
        f'<aside class="note note-{escape(tone)}">'
        f'<div class="note-title">{inline(title)}</div>'
        f"<p>{inline(block.get('text', ''))}</p></aside>"
    )


def _table(block):
    head = "".join(f"<th>{inline(cell)}</th>" for cell in block.get("head", []))
    body = "".join(
        "<tr>" + "".join(f"<td>{inline(cell)}</td>" for cell in row) + "</tr>"
        for row in block.get("rows", [])
    )
    return (
        '<div class="table-wrap"><table>'
        f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"
    )


def render_theory(blocks):
    """Возвращает (html, оглавление)."""
    parts = []
    toc = []
    for index, block in enumerate(blocks):
        kind = block.get("type")
        if kind == "h":
            anchor = f"section-{index}"
            toc.append({"id": anchor, "text": block.get("text", "")})
            parts.append(f'<h2 id="{anchor}">{inline(block.get("text", ""))}</h2>')
        elif kind == "p":
            parts.append(f"<p>{inline(block.get('text', ''))}</p>")
        elif kind == "code":
            parts.append(_code_block(block))
        elif kind == "note":
            parts.append(_note(block))
        elif kind == "ul":
            items = "".join(f"<li>{inline(item)}</li>" for item in block.get("items", []))
            parts.append(f"<ul>{items}</ul>")
        elif kind == "ol":
            items = "".join(f"<li>{inline(item)}</li>" for item in block.get("items", []))
            parts.append(f"<ol>{items}</ol>")
        elif kind == "table":
            parts.append(_table(block))
        elif kind == "quote":
            author = f"<cite>{inline(block['author'])}</cite>" if block.get("author") else ""
            parts.append(f'<blockquote>{inline(block.get("text", ""))}{author}</blockquote>')
    return mark_safe("\n".join(parts)), toc
