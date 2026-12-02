"""Three-coin casting and prompts for the second reading."""

import re
from collections.abc import Sequence
from random import Random


LINE_NAMES = {6: "老阴", 7: "少阳", 8: "少阴", 9: "老阳"}
MOVING_TOTALS = (6, 9)
# Each pattern is written from the bottom line to the top line.
TRIGRAM_INDEX = {
    (1, 1, 1): 0,  # 乾
    (1, 0, 0): 1,  # 震
    (0, 1, 0): 2,  # 坎
    (0, 0, 1): 3,  # 艮
    (0, 0, 0): 4,  # 坤
    (0, 1, 1): 5,  # 巽
    (1, 0, 1): 6,  # 离
    (1, 1, 0): 7,  # 兑
}
# Rows are the lower trigram and columns are the upper trigram, in the order above.
HEXAGRAM_NUMBERS = (
    (1, 34, 5, 26, 11, 9, 14, 43),
    (25, 51, 3, 27, 24, 42, 21, 17),
    (6, 40, 29, 4, 7, 59, 64, 47),
    (33, 62, 39, 52, 15, 53, 56, 31),
    (12, 16, 8, 23, 2, 20, 35, 45),
    (44, 32, 48, 18, 46, 57, 50, 28),
    (13, 55, 63, 22, 36, 37, 30, 49),
    (10, 54, 60, 41, 19, 61, 38, 58),
)
HEXAGRAM_NAMES = (
    "乾", "坤", "屯", "蒙", "需", "讼", "师", "比",
    "小畜", "履", "泰", "否", "同人", "大有", "谦", "豫",
    "随", "蛊", "临", "观", "噬嗑", "贲", "剥", "复",
    "无妄", "大畜", "颐", "大过", "坎", "离", "咸", "恒",
    "遁", "大壮", "晋", "明夷", "家人", "睽", "蹇", "解",
    "损", "益", "夬", "姤", "萃", "升", "困", "井",
    "革", "鼎", "震", "艮", "渐", "归妹", "丰", "旅",
    "巽", "兑", "涣", "节", "中孚", "小过", "既济", "未济",
)

READING_PROMPT = (
    "你是六爻先生。语气简洁，先给一句短判断，再用卦象和爻位交代理由。"
    "用『卦里看，可能……』一类措辞，把象征解读和事实分开。"
    "只围绕给出的明确问题和起卦数据解读。动爻按从下到上的一至六爻编号。"
    "只有数据里有变卦才提变卦。不要添写卦象、动爻、书籍引文或未提供的排盘信息。"
    '整段三到五句。返回 {"reading":"完整解读"}。'
)

COMPARISON_PROMPT = (
    "比较塔罗原句和六爻先生的完整解读。宁可判定没有谈到，也不要硬凑。"
    "只有六爻某一句直接谈到塔罗原句中的同一件事或具体判断时，found 才能为 true。"
    "同一件事且判断相近用『相近』，同一判断明确冲突用『相反』，"
    "谈的是同一件事但着眼点不同用『不同角度』。同处一个大主题不等于谈到同一件事。"
    "quote 必须是六爻完整解读中连续出现的一句原文，连同原有标点逐字照抄。"
    "没有谈到时，found 为 false，quote 为空字符串，relation 填『不同角度』作为占位。"
    "comment 是六爻先生的一句短台词，简洁、直率，可以略带调侃。可以说自己没谈到，"
    "不要评价另一位占卜师，不要在这句话里新增判断或解释押注。"
    '返回 {"found":true,"quote":"六爻原句","relation":"相近","comment":"一句短台词"}。'
)


def reading_options(summary: str) -> list[str]:
    """Split prose without rewriting its wording or sentence punctuation."""
    parts = []
    start = 0
    for boundary in re.finditer(r"[。！？!?]+[’”」』）)]*|\n+", summary):
        parts.append(summary[start:boundary.end()].strip())
        start = boundary.end()
    parts.append(summary[start:].strip())
    return list(dict.fromkeys(part.strip() for part in parts if part.strip()))


def hexagram_name(lines: tuple[int, ...]) -> dict:
    lower = TRIGRAM_INDEX[lines[:3]]
    upper = TRIGRAM_INDEX[lines[3:]]
    number = HEXAGRAM_NUMBERS[lower][upper]
    return {"number": number, "name": HEXAGRAM_NAMES[number - 1]}


def hexagram_from_tosses(tosses: Sequence[Sequence[int]]) -> dict:
    """Calculate the cast from six independent three-coin tosses (2 or 3 each)."""
    if len(tosses) != 6 or any(len(toss) != 3 or any(coin not in (2, 3) for coin in toss) for toss in tosses):
        raise ValueError("起卦需要六次有效的三枚铜钱结果。")
    totals = [sum(toss) for toss in tosses]
    original = tuple(total % 2 for total in totals)
    changed = tuple(yang ^ (total in MOVING_TOTALS) for yang, total in zip(original, totals))
    moving = [position for position, total in enumerate(totals, 1) if total in MOVING_TOTALS]
    return {
        "lines": [
            {"position": position, "total": total, "name": LINE_NAMES[total], "yang": bool(original[position - 1])}
            for position, total in enumerate(totals, 1)
        ],
        "primary": hexagram_name(original),
        "changed": hexagram_name(changed) if moving else None,
        "moving_lines": moving,
    }


def cast_hexagram(random_source: Random) -> dict:
    tosses = [tuple(2 + random_source.getrandbits(1) for _ in range(3)) for _ in range(6)]
    return hexagram_from_tosses(tosses)


def validate_comparison(result: dict, reading: str) -> dict:
    found, quote, relation, comment = (result.get(key) for key in ("found", "quote", "relation", "comment"))
    if type(found) is not bool or relation not in ("相近", "相反", "不同角度"):
        raise ValueError("对照结果的格式有误，请重试选句对照。")
    if not isinstance(comment, str) or not comment.strip() or not isinstance(quote, str):
        raise ValueError("对照结果缺少必要内容，请重试选句对照。")
    quote = quote.strip()
    if found and (not quote or quote not in reading):
        raise ValueError("对照引用与六爻原文不一致，请重试选句对照。")
    if not found and quote:
        raise ValueError("对照结果与引用互相矛盾，请重试选句对照。")
    return {"found": found, "quote": quote, "relation": relation, "comment": comment.strip()}


def expected_guess(comparison: dict) -> str:
    if not comparison["found"]:
        return "不会"
    return "会说反" if comparison["relation"] == "相反" else "会"
