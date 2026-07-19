"""Safe, deliberately limited Markdown-to-HTML rendering."""

import html
import re

_HEADING = re.compile(r"^(#{1,6})\s+(.+)$")
_ORDERED_ITEM = re.compile(r"^\d+\.\s+(.+)$")
_INLINE_CODE = re.compile(r"`([^`]+)`")
_BOLD = re.compile(r"\*\*([^*]+)\*\*")
_EMPHASIS = re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)")


def extract_headings(markdown: str) -> frozenset[str]:
    return frozenset(
        match.group(2).strip()
        for line in markdown.splitlines()
        if (match := _HEADING.match(line.strip()))
    )


def _inline(value: str) -> str:
    escaped = html.escape(value, quote=True)
    escaped = _INLINE_CODE.sub(r"<code>\1</code>", escaped)
    escaped = _BOLD.sub(r"<strong>\1</strong>", escaped)
    return _EMPHASIS.sub(r"<em>\1</em>", escaped)


def render_markdown(markdown: str) -> str:
    """Render the documented content subset while escaping raw HTML."""
    output: list[str] = []
    paragraph: list[str] = []
    list_type: str | None = None
    code_lines: list[str] | None = None

    def flush_paragraph() -> None:
        if paragraph:
            output.append(f"<p>{_inline(' '.join(paragraph))}</p>")
            paragraph.clear()

    def close_list() -> None:
        nonlocal list_type
        if list_type:
            output.append(f"</{list_type}>")
            list_type = None

    for raw_line in markdown.splitlines():
        line = raw_line.rstrip()
        if code_lines is not None:
            if line.strip().startswith("```"):
                output.append(
                    "<pre><code>" + html.escape("\n".join(code_lines)) + "</code></pre>"
                )
                code_lines = None
            else:
                code_lines.append(line)
            continue
        if line.strip().startswith("```"):
            flush_paragraph()
            close_list()
            code_lines = []
            continue
        if not line.strip():
            flush_paragraph()
            close_list()
            continue
        if match := _HEADING.match(line.strip()):
            flush_paragraph()
            close_list()
            level = len(match.group(1))
            output.append(f"<h{level}>{_inline(match.group(2).strip())}</h{level}>")
            continue
        stripped = line.strip()
        ordered_match = _ORDERED_ITEM.match(stripped)
        desired_list = (
            "ul" if stripped.startswith("- ") else "ol" if ordered_match else None
        )
        if desired_list:
            flush_paragraph()
            if list_type != desired_list:
                close_list()
                list_type = desired_list
                output.append(f"<{list_type}>")
            if desired_list == "ul":
                item = stripped[2:]
            elif ordered_match is not None:
                item = ordered_match.group(1)
            else:  # pragma: no cover - guarded by desired_list
                continue
            output.append(f"<li>{_inline(item)}</li>")
            continue
        close_list()
        paragraph.append(stripped)

    flush_paragraph()
    close_list()
    if code_lines is not None:
        output.append(
            "<pre><code>" + html.escape("\n".join(code_lines)) + "</code></pre>"
        )
    return "\n".join(output)
