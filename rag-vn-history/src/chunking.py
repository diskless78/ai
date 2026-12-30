"""Step 2: clean the raw articles and split them into chunks.

Run `python -m src.chunking` to print statistics and write a readable preview to data/chunks/.
"""
import re
from dataclasses import dataclass

import yaml
from transformers import AutoTokenizer

from src.config import EMBEDDING_MODEL, RAW_DATA_DIR, ROOT_DIR

MAX_TOKENS = 450       # chunk body, without the title/section prefix
OVERLAP_TOKENS = 50    # repeated from the previous chunk of the same section
INTRO_SECTION = "Giới thiệu"
SKIP_SECTIONS = ("Tham khảo", "Chú thích", "Liên kết ngoài", "Xem thêm", "Thế phả",
                 "Thư mục", "Đọc thêm", "Nguồn sơ cấp")
HEADING = re.compile(r"^(={2,5}) (.+?) \1$")
PREVIEW_DIR = ROOT_DIR / "data" / "chunks"

tokenizer = AutoTokenizer.from_pretrained(EMBEDDING_MODEL)


@dataclass
class Chunk:
    id: str
    title: str
    section: str
    period: str
    sort_order: int
    url: str
    text: str


@dataclass
class Unit:
    """Smallest piece that is never split: a sentence, a list item or a table row."""
    text: str
    joiner: str  # what separates it from the unit before it
    tokens: int


def count_tokens(text: str) -> int:
    return len(tokenizer.encode(text, add_special_tokens=False))


def read_article(path) -> tuple[dict, str]:
    _, front_matter, body = path.read_text(encoding="utf-8").split("---\n", 2)
    return yaml.safe_load(front_matter), body


def split_sections(body: str) -> list[tuple[str, list[str]]]:
    """Return (section path, lines) pairs, leaving out skipped sections and their subsections."""
    sections, path, lines = [], {}, []

    def flush():
        names = [path[level] for level in sorted(path)]
        if lines and not any(name.startswith(SKIP_SECTIONS) for name in names):
            sections.append((" > ".join(names) or INTRO_SECTION, lines.copy()))
        lines.clear()

    for line in body.splitlines():
        heading = HEADING.match(line)
        if heading:
            flush()
            level = len(heading[1])
            path = {k: v for k, v in path.items() if k < level}
            path[level] = heading[2]
        elif line.strip():
            lines.append(line.strip())
    flush()
    return sections


def split_sentences(line: str) -> list[str]:
    """Split a paragraph after . ! ? when the next word starts with a capital letter."""
    sentences = []
    for part in re.split(r"(?<=[.!?…])\s+", line):
        if sentences and not (part[0].isupper() or part[0] in '"“('):
            sentences[-1] += " " + part
        else:
            sentences.append(part)
    return sentences


def to_units(lines: list[str]) -> list[Unit]:
    units = []
    for line in lines:
        parts = [line] if line.startswith("- ") else split_sentences(line)
        for index, part in enumerate(parts):
            units.append(Unit(part, "\n" if index == 0 else " ", count_tokens(part)))
    return units


def pack(units: list[Unit]) -> list[str]:
    """Fill chunks up to MAX_TOKENS, overlapping neighbours by whole units."""
    chunks, current, size, new_units = [], [], 0, 0
    for unit in units:
        if new_units and size + unit.tokens > MAX_TOKENS:
            chunks.append(current)
            overlap, overlap_size = [], 0
            for previous in reversed(current):
                if overlap_size + previous.tokens > OVERLAP_TOKENS:
                    break
                overlap.insert(0, previous)
                overlap_size += previous.tokens
            current, size, new_units = overlap, overlap_size, 0
        current.append(unit)
        size += unit.tokens
        new_units += 1
    if new_units:
        chunks.append(current)
    return ["".join(u.joiner + u.text for u in chunk).strip() for chunk in chunks]


def chunk_article(path) -> list[Chunk]:
    meta, body = read_article(path)
    chunks = []
    for section, lines in split_sections(body):
        for content in pack(to_units(lines)):
            chunks.append(Chunk(
                id=f"{path.stem}-{len(chunks) + 1:03d}",
                title=meta["title"],
                section=section,
                period=meta["period"],
                sort_order=meta["sort_order"],
                url=meta["url"],
                text=f"{meta['title']} > {section}\n{content}",
            ))
    return chunks


def main() -> None:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    for path in sorted(RAW_DATA_DIR.glob("*.md")):
        chunks = chunk_article(path)
        sizes = sorted(count_tokens(c.text) for c in chunks)
        max_bytes = max(len(c.text.encode()) for c in chunks)
        print(f"{path.stem}: {len(chunks)} chunks | tokens min {sizes[0]}, "
              f"median {sizes[len(sizes) // 2]}, max {sizes[-1]} | largest {max_bytes} bytes")
        preview = "\n\n".join(f"## {c.id} ({count_tokens(c.text)} tokens)\n\n{c.text}" for c in chunks)
        (PREVIEW_DIR / path.name).write_text(preview + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
