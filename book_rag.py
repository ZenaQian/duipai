import re
import unicodedata
from html.parser import HTMLParser
from pathlib import Path

import requests


ONLINE_SECTION = "https://en.wikisource.org/wiki/The_Pictorial_Key_to_the_Tarot/Part_3#283"
FIRST_PDF_PAGE = 296
LAST_PDF_PAGE = 300
ENTRY = re.compile(r"^[ \t]*(\d{1,2}|Zer[ \t]*o)\.[ \t]+[A-Za-z][^\n—]{0,55}—", re.IGNORECASE | re.MULTILINE)
REVERSED = re.compile(r"\bReversed\s*:\s*", re.IGNORECASE)
HEADER = re.compile(r"(?:\d*thepictorialkeytothetarot|outermethodoftheoracles\d+)")
OCR_CORRECTIONS = {
    "}^et": "yet",
    "w ill": "will",
    "fem ale": "female",
    "Equit)^": "Equity,",
    "trium ph": "triumph",
    "m arry": "marry",
    "Q uerent": "Querent",
    "simpHcity": "simplicity",
}


def _entry_id(heading):
    number = heading.group(1)
    return int(number) if number.isdigit() else 0


def _normalize(text):
    text = unicodedata.normalize("NFKC", text).replace("\u200b", "")
    text = re.sub(r"[\u00ad-][ \t]*\n[ \t]*(?=[a-z])", "", text)
    text = text.replace("\u00ad", "")
    for original, corrected in OCR_CORRECTIONS.items():
        text = text.replace(original, corrected)
    return text


def _entries(text):
    text = _normalize(text)
    headings = list(ENTRY.finditer(text))
    if [_entry_id(heading) for heading in headings] != [*range(1, 21), 0, 21]:
        raise ValueError("无法在原书第 283–287 页识别完整的 22 张牌。")
    entries = {}
    for index, heading in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        paragraph = " ".join(text[heading.end():end].split())
        paragraph = paragraph.split("It will be seen that", 1)[0].strip()
        parts = REVERSED.split(paragraph, maxsplit=1)
        if len(parts) != 2 or not all(parts):
            raise ValueError("原书的正位或逆位文字读取不完整。")
        entries[_entry_id(heading)] = {"正位": parts[0].strip(), "逆位": parts[1].strip()}
    return entries


def load_pdf(source, filename=None):
    try:
        from pypdf import PdfReader
        from pypdf.errors import PdfReadError
    except ImportError:
        raise ValueError("请先安装 pypdf，再重启《对牌》。") from None

    try:
        reader = PdfReader(source)
        if reader.is_encrypted or len(reader.pages) != 353:
            raise ValueError("请选择 353 页的 Waite 1922 年再版 PDF。")
        pages = {}
        for number in range(FIRST_PDF_PAGE, LAST_PDF_PAGE + 1):
            lines = (reader.pages[number - 1].extract_text() or "").splitlines()
            pages[number] = "\n".join(
                line for line in lines if not HEADER.fullmatch(re.sub(r"\W+", "", line.casefold()))
            )
    except (PdfReadError, OSError) as error:
        raise ValueError("原书 PDF 无法读取，请确认文件已下载完成。") from error

    entries = _entries("\n".join(pages.values()))
    starts = [
        (_entry_id(heading), number)
        for number, text in pages.items()
        for heading in ENTRY.finditer(text)
    ]
    index = {}
    for i, (card_id, first_page) in enumerate(starts):
        first_printed = first_page - 13
        last_page = starts[i + 1][1] if i + 1 < len(starts) else LAST_PDF_PAGE
        printed = str(first_printed) if first_page == last_page else f"{first_printed}–{last_page - 13}"
        for orientation, text in entries[card_id].items():
            direction = "reversed" if orientation == "逆位" else "upright"
            passages = re.split(r"\s*;\s*|(?<=\.)\s+(?=[A-Z])", text)
            index[card_id, orientation] = [
                {
                    "id": f"book-{card_id:02}-{direction}-{part}",
                    "summary": paragraph.strip(),
                    "context": text,
                    "page": printed,
                    "filename": filename or Path(source).name,
                }
                for part, paragraph in enumerate(passages, 1)
                if paragraph.strip()
            ]
    return index


def retrieve_passage(index, card_id, orientation):
    return index.get((card_id, orientation), [])


class _SectionText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in ("p", "br"):
            self.parts.append("\n")

    def handle_data(self, data):
        self.parts.append(data.replace("\n", " "))


def fetch_online_entries():
    response = requests.get(
        ONLINE_SECTION.split("#")[0],
        headers={"User-Agent": "Duipai/1.0 (Waite source verification for a student project)"},
        timeout=(6, 8),
    )
    response.raise_for_status()
    html = response.text
    start = html.index("THE GREATER ARCANA AND THEIR DIVINATORY MEANINGS")
    end = html.index("SOME ADDITIONAL MEANINGS OF THE LESSER ARCANA", start)
    parser = _SectionText()
    parser.feed(html[start:end])
    return _entries("".join(parser.parts))


def online_matches(entries, card_id, orientation, excerpt):
    original = entries.get(card_id, {}).get(orientation, "")
    # Ignore differences in punctuation and spacing between the PDF OCR and transcription.
    excerpt_key = re.sub(r"[^\w]", "", excerpt.casefold())
    original_key = re.sub(r"[^\w]", "", original.casefold())
    return bool(excerpt_key) and excerpt_key in original_key
