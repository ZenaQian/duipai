"""Streamlit interaction for one question with two independent readings."""

from datetime import datetime
from random import Random
from time import sleep
from zoneinfo import ZoneInfo

import requests
import streamlit as st

from liuyao import (
    COMPARISON_PROMPT,
    READING_PROMPT,
    cast_hexagram,
    expected_guess,
    reading_options,
    validate_comparison,
)


def render_note(note, prose):
    with st.container(border=True):
        st.caption(f"便签 · {note['date']}")
        prose(note["question"])
        prose(note["tarot_quote"])


def render_cast(slot, cast, *, animate=False):
    lines = cast["lines"]
    counts = range(1, len(lines) + 1) if animate else (len(lines),)
    for count in counts:
        with slot.container():
            st.caption(f"铜钱起卦 · {count} / {len(lines)} 爻")
            for line in reversed(lines[:count]):
                mark = "━━━━━━" if line["yang"] else "━━　━━"
                moving = " · 动" if line["position"] in cast["moving_lines"] else ""
                st.text(f"第 {line['position']} 爻　{mark}　{line['name']}{moving}")
            if count == len(lines):
                primary, changed = cast["primary"], cast["changed"]
                st.caption(f"本卦 · {primary['name']}　变卦 · {changed['name'] if changed else '无'}")
        if animate and count < len(lines):
            sleep(0.16)


def complete_dual_reading(flow, liuyao, config, ask_model, cast_slot):
    if "cast" not in liuyao:
        liuyao["cast"] = cast_hexagram(Random())
        render_cast(cast_slot, liuyao["cast"], animate=True)

    note = flow["note"]
    if "reading" not in liuyao:
        with st.spinner("六爻先生在看卦……"):
            result = ask_model(
                config,
                READING_PROMPT,
                {"question": note["confirmed_question"], "cast": liuyao["cast"]},
            )
            reading = result.get("reading")
            if not isinstance(reading, str) or not reading.strip():
                raise ValueError("六爻解读缺少正文。卦象已保留，可以重试解读。")
            liuyao["reading"] = reading.strip()

    with st.spinner("正在翻找六爻原话……"):
        result = ask_model(
            config,
            COMPARISON_PROMPT,
            {"tarot_quote": note["tarot_quote"], "liuyao_reading": liuyao["reading"]},
        )
        flow["comparison"] = validate_comparison(result, liuyao["reading"])


def render_reveal(flow, liuyao, prose):
    note = flow["note"]
    comparison = flow["comparison"]
    expected = expected_guess(comparison)
    correct = note["guess"] == expected
    liuyao_quote = comparison["quote"] if comparison["found"] else "这份解读没有谈到这一点"
    notes = st.session_state.setdefault("dual_notes", [])
    if not any(saved["reading_id"] == flow["reading_id"] for saved in notes):
        notes.append({
            **note,
            "reading_id": flow["reading_id"],
            "liuyao_quote": liuyao_quote,
            "found": comparison["found"],
            "relation": comparison["relation"] if comparison["found"] else None,
            "expected_guess": expected,
            "guess_correct": correct,
        })

    left, right = st.columns(2)
    with left, st.container(border=True):
        st.caption("塔罗师")
        prose(note["tarot_quote"])
    with right, st.container(border=True):
        st.caption("六爻先生" + (f" · {comparison['relation']}" if comparison["found"] else ""))
        prose(liuyao_quote)
    prose(comparison["comment"])
    if correct:
        st.success(f"押对了，这一轮是「{expected}」。")
    else:
        st.info(f"这回猜岔了，揭晓的是「{expected}」。")
    with st.expander("查看六爻完整解读"):
        prose(liuyao["reading"])
    st.caption("便签已保存到本次会话。")


def show_dual_reading(round_data, summary, config, *, ask_model, show_error, prose):
    serial = round_data["serial"]
    revision = len(round_data.get("earlier_spread_readings", ()))
    reading_id = (serial, revision)
    widget_suffix = f"{serial}_{revision}"
    flow = st.session_state.get("dual_flow", {})
    if flow.get("reading_id") != reading_id:
        flow = st.session_state["dual_flow"] = {"reading_id": reading_id}
    liuyao = st.session_state.get("dual_liuyao", {})
    if liuyao.get("round_serial") != serial:
        liuyao = st.session_state["dual_liuyao"] = {"round_serial": serial}

    st.subheader("划一句你最在意的话")
    if "note" not in flow:
        options = reading_options(summary)
        quote = st.radio("塔罗整组解读", options, index=None, key=f"dual_quote_{widget_suffix}")
        if quote is None:
            return

        draft = flow.get("draft")
        if draft is None or draft["tarot_quote"] != quote:
            draft = flow["draft"] = {
                "date": datetime.now(ZoneInfo("Asia/Shanghai")).date().isoformat(),
                "question": round_data["original"],
                "confirmed_question": round_data["question"],
                "tarot_quote": quote,
            }
        render_note(draft, prose)
        guess = st.radio(
            "六爻先生会提到这件事吗？", ("会", "不会", "会说反"), index=None,
            key=f"dual_guess_{widget_suffix}_{options.index(quote)}", horizontal=True,
        )
        if guess is not None and st.button(
            "请六爻先生起卦", key=f"dual_start_{widget_suffix}", disabled=not all(config),
        ):
            flow["note"] = {**flow.pop("draft"), "guess": guess}
            flow["pending"] = True
            st.rerun()
        if guess is not None and not all(config):
            st.caption("在左侧填好模型设置后，就可以请六爻先生起卦。")
        return

    render_note(flow["note"], prose)
    st.caption(f"你的押注 · {flow['note']['guess']}")
    st.caption("六爻解读由模型依据本次卦象与爻位生成，未引用书籍原文。")
    cast_slot = st.empty()
    if "cast" in liuyao:
        render_cast(cast_slot, liuyao["cast"])

    if "comparison" in flow:
        render_reveal(flow, liuyao, prose)
        return

    if flow.pop("pending", False):
        try:
            complete_dual_reading(flow, liuyao, config, ask_model, cast_slot)
        except (requests.RequestException, ValueError) as error:
            show_error(error)
        else:
            st.rerun()

    if "reading" in liuyao:
        with st.expander("查看六爻完整解读"):
            prose(liuyao["reading"])
        st.caption("暂未判定押注。重试时会用这份六爻原文重新对照。")
        retry_label = "重试选句对照"
    else:
        st.caption("卦象已保留，可以用同一卦重试。")
        retry_label = "重试六爻解读"
    if st.button(retry_label, key=f"dual_retry_{widget_suffix}", disabled=not all(config)):
        flow["pending"] = True
        st.rerun()
