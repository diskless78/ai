"""Convert rendered Wikipedia HTML to plain text, keeping headings and tables."""
import re

from bs4 import BeautifulSoup, Tag

# Page furniture that carries no article content
SKIP_SELECTORS = (
    "style, script, sup.reference, .mw-editsection, .navbox, .vertical-navbox, .sidebar, .reflist, "
    ".references, .toc, .ambox, .hatnote, .metadata, .noprint, .gallery, figure, .thumb, .sistersitebox"
)
HEADINGS = {"h2": "==", "h3": "===", "h4": "====", "h5": "====="}


def clean(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return re.sub(r"\s+([,.;:)\]])", r"\1", text).strip()


def cell_text(cell: Tag) -> str:
    return clean(cell.get_text(" "))


def table_rows(table: Tag) -> list[list[tuple[str, bool]]]:
    """Expand rowspan and colspan into a grid of (text, is_header) cells."""
    grid, spans = [], {}  # spans: column -> (cell, rows still to fill)
    for tr in table.find_all("tr"):
        if tr.find_parent("table") is not table:
            continue
        cells = iter(tr.find_all(["td", "th"], recursive=False))
        row, column = [], 0
        while True:
            if column in spans:
                value, left = spans.pop(column)
                row.append(value)
                if left > 1:
                    spans[column] = (value, left - 1)
                column += 1
                continue
            cell = next(cells, None)
            if cell is None:
                if not any(c > column for c in spans):
                    break
                row.append(("", False))
                column += 1
                continue
            text = cell_text(cell)
            # Some tables mark the header row with bold text instead of <th>
            bold = clean(" ".join(b.get_text(" ") for b in cell.find_all("b")))
            value = (text, cell.name == "th" or bool(text) and bold == text)
            rowspan = int(re.sub(r"\D", "", cell.get("rowspan", "")) or 1)
            colspan = int(re.sub(r"\D", "", cell.get("colspan", "")) or 1)
            for _ in range(colspan):
                row.append(value)
                if rowspan > 1:
                    spans[column] = (value, rowspan - 1)
                column += 1
        grid.append(row)
    return grid


def table_to_text(table: Tag) -> str:
    """One line per row. Data tables repeat the column name in every line."""
    lines, header = [], []
    is_data_table = "wikitable" in table.get("class", [])
    for row in table_rows(table):
        values = [text for text, _ in row]
        if not any(values):
            continue
        if not header and all(is_header for text, is_header in row if text):
            distinct = len(set(values))
            if distinct == 1:
                lines.append(values[0])  # a title spanning the whole table
                continue
            if distinct > 2 or is_data_table:
                header = values
                continue
        if len(row) > 1 and len(set(values)) == 1:
            lines.append(values[0])  # one cell spanning the whole row
            continue
        parts, previous = [], None
        for index, text in enumerate(values):
            if not text or text == previous:
                previous = text
                continue
            name = header[index] if index < len(header) else ""
            parts.append(f"{name}: {text}" if name and name != text else text)
            previous = text
        lines.append("- " + "; ".join(parts))
    return "\n".join(lines)


def walk(node: Tag, blocks: list[str]) -> None:
    for child in node.find_all(recursive=False):
        if child.name in HEADINGS:
            marks = HEADINGS[child.name]
            blocks.append(f"{marks} {cell_text(child)} {marks}")
        elif child.name == "table":
            blocks.append(table_to_text(child))
        elif child.name in ("ul", "ol"):
            items = (cell_text(li) for li in child.find_all("li", recursive=False))
            blocks.append("\n".join(f"- {item}" for item in items if item))
        elif child.name in ("p", "blockquote", "dl", "pre"):
            blocks.append(cell_text(child))
        else:
            walk(child, blocks)


def html_to_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for element in soup.select(SKIP_SELECTORS):
        element.decompose()
    blocks: list[str] = []
    walk(soup.select_one(".mw-parser-output") or soup, blocks)
    return "\n\n".join(block for block in blocks if block)
