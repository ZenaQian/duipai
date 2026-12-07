import re
import unicodedata
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path

import requests


ONLINE_SECTION = "https://en.wikisource.org/wiki/The_Pictorial_Key_to_the_Tarot/Part_3#283"
WAITE_TITLE = "A. E. Waite · The Pictorial Key to the Tarot"
SYMBOLS = "牌面象征"
CARD_TITLES = (
    ("The Fool", "愚人"), ("The Magician", "魔术师"), ("The High Priestess", "女祭司"),
    ("The Empress", "皇后"), ("The Emperor", "皇帝"), ("The Hierophant", "教皇"),
    ("The Lovers", "恋人"), ("The Chariot", "战车"), ("Strength", "Fortitude", "力量"),
    ("The Hermit", "隐士"), ("Wheel of Fortune", "命运之轮"), ("Justice", "正义"),
    ("The Hanged Man", "倒吊人"), ("Death", "死神"), ("Temperance", "节制"),
    ("The Devil", "恶魔"), ("The Tower", "高塔"), ("The Star", "星星"),
    ("The Moon", "月亮"), ("The Sun", "太阳"), ("Judgement", "Judgment", "The Last Judgment", "审判"),
    ("The World", "世界"),
)
HEADINGS = {name.casefold().removeprefix("the "): card_id for card_id, names in enumerate(CARD_TITLES) for name in names}
CARD_NUMBER = re.compile(r"^(?:[IVX]{1,5}|\d{1,2}|ZERO)(?:\s*[.：:、—–-]\s*|\s+)", re.IGNORECASE)
NUMBER_LINE = re.compile(r"^(?:[IVXO0]+)[ .]*$", re.IGNORECASE)
ARCANA_END = re.compile(r"^(?:the )?minor arcana|^小阿卡纳", re.IGNORECASE)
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


def _clean_page_header(text):
    lines = text.splitlines()
    return "\n".join(
        line for line in lines
        if not HEADER.fullmatch(re.sub(r"\W+", "", line.casefold()))
        and not re.fullmatch(r"thedoctrinebehindtheveil[0-9io-]*", re.sub(r"\W+", "", line.casefold()))
    )


def _passages(text):
    sentences = re.split(r"(?<=[。！？])\s*|(?<=[.!?])\s+(?=[A-Z])", " ".join(text.split()))
    chunks = []
    current = ""
    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        if current and len(current) + len(sentence) > 480:
            chunks.append(current)
            current = ""
        current = f"{current} {sentence}".strip()
    if current:
        chunks.append(current)
    return chunks


def _symbol_records(text, card_id, source_id, title, page, filename, printed=False):
    return [
        {"id": f"{source_id}-image-{card_id:02}-{number}", "summary": passage,
         "page": page, "title": title, "filename": filename, "printed": printed}
        for number, passage in enumerate(_passages(text)[:4], 1)
    ]


def _waite_symbols(reader, filename):
    result = {}
    for ordinal, card_id in enumerate([*range(1, 21), 0, 21]):
        number = 85 + ordinal * 4
        start = _clean_page_header(reader.pages[number - 1].extract_text() or "").splitlines()
        end = _clean_page_header(reader.pages[number + 2].extract_text() or "")
        heading = next((i for i, line in enumerate(start[:7]) if NUMBER_LINE.fullmatch(line.strip())), None)
        if heading is None:
            continue
        body = start[heading + (3 if card_id == 0 else 2):]
        text = _normalize("\n".join([*body, end])).strip()
        if text:
            page = f"{number - 13}–{number - 10}" if end.strip() else str(number - 13)
            result[card_id, SYMBOLS] = _symbol_records(text, card_id, "waite", WAITE_TITLE, page, filename, printed=True)
    return result


def _additional_symbols(reader, filename):
    title = (reader.metadata.title or "").strip() if reader.metadata else ""
    title = title or Path(filename).stem
    source_id = sha256(filename.encode("utf-8")).hexdigest()[:12]
    pages = [(page.extract_text() or "").splitlines() for page in reader.pages]
    starts = []
    for number, lines in enumerate(pages):
        matches = []
        for i, line in enumerate(lines):
            clean = CARD_NUMBER.sub("", _normalize(line).strip()).casefold()
            card_id = HEADINGS.get(clean.removeprefix("the "))
            if card_id is not None:
                matches.append((number, i, card_id))
            elif ARCANA_END.fullmatch(clean):
                matches.append((number, i, None))
        if len(matches) == 1:
            starts.extend(matches)
    result = {}
    for j, (number, line, card_id) in enumerate(starts):
        if card_id is None:
            continue
        end_page, end_line, _ = starts[j + 1] if j + 1 < len(starts) else (number + 3, 0, None)
        end_page, end_line = (number + 3, 0) if end_page > number + 3 else (end_page, end_line)
        if end_page == number:
            body = pages[number][line + 1:end_line]
        else:
            body = [*pages[number][line + 1:], *(text for page in pages[number + 1:end_page] for text in page)]
            if end_page < len(pages):
                body.extend(pages[end_page][:end_line])
        text = _normalize("\n".join(body)).strip()
        if len(text) < 100:
            continue
        last_number = min(end_page + (1 if end_line else 0), len(pages))
        page = f"{number + 1}–{last_number}" if last_number > number + 1 else str(number + 1)
        records = result.setdefault((card_id, SYMBOLS), [])
        records.extend(_symbol_records(text, card_id, f"{source_id}-{number + 1}", title, page, filename)[:4 - len(records)])
    if len(result) < 3:
        raise ValueError("没有识别到足够的牌名小节。请使用可选中文字、以牌名为章节标题的 PDF。")
    return result


def load_pdf(source, filename=None):
    try:
        from pypdf import PdfReader
        from pypdf.errors import PdfReadError
    except ImportError:
        raise ValueError("请先安装 pypdf，再重启《对牌》。") from None

    try:
        reader = PdfReader(source)
        if reader.is_encrypted:
            raise ValueError("请提供可直接打开的 PDF。")
        name = filename or Path(source).name
        if len(reader.pages) == 353:
            pages = {
                number: _clean_page_header(reader.pages[number - 1].extract_text() or "")
                for number in range(FIRST_PDF_PAGE, LAST_PDF_PAGE + 1)
            }
            try:
                entries = _entries("\n".join(pages.values()))
            except ValueError:
                return _additional_symbols(reader, name)
        else:
            return _additional_symbols(reader, name)
        index = _waite_symbols(reader, name)
    except (PdfReadError, OSError) as error:
        raise ValueError("原书 PDF 无法读取，请确认文件已下载完成。") from error

    starts = [
        (_entry_id(heading), number)
        for number, text in pages.items()
        for heading in ENTRY.finditer(text)
    ]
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
                    "filename": name,
                }
                for part, paragraph in enumerate(passages, 1)
                if paragraph.strip()
            ]
    return index


def merge_indexes(indexes):
    merged = {}
    seen = set()
    for index in indexes:
        for key, passages in index.items():
            for passage in passages:
                if passage["id"] not in seen:
                    merged.setdefault(key, []).append(passage)
                    seen.add(passage["id"])
    return merged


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
