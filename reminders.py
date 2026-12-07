"""User-approved reminders saved on the computer running the assistant."""

import json
import sqlite3
from datetime import datetime
from uuid import uuid4
from zoneinfo import ZoneInfo

import requests
import streamlit as st


def read_notes(path):
    if not path.exists():
        return []
    with sqlite3.connect(path, timeout=10) as connection:
        rows = connection.execute("SELECT body FROM reminders ORDER BY updated_at DESC").fetchall()
    return [json.loads(body) for (body,) in rows]


def save_note(path, note):
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path, timeout=10) as connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS reminders "
            "(id TEXT PRIMARY KEY, body TEXT NOT NULL, updated_at TEXT NOT NULL)"
        )
        connection.execute(
            "INSERT INTO reminders (id, body, updated_at) VALUES (?, ?, ?) "
            "ON CONFLICT(id) DO UPDATE SET body=excluded.body, updated_at=excluded.updated_at",
            (note["id"], json.dumps(note, ensure_ascii=False), note["updated_at"]),
        )


def show_note_editor(round_data, reading, reflection, path, prose):
    st.subheader("留一句下次可以用的提示")
    st.caption("你可以改写它，也可以这次先不用。提示会保存在这台电脑上。")
    revisit = reflection["revisit"]
    note_id = reflection.setdefault("note_id", uuid4().hex)
    draft = reflection.get("note_draft", {})
    with st.container(border=True, key="reminder_editor"):
        with st.form(f"reminder_{note_id}"):
            trigger = st.text_input(
                "什么时候想起它", value=draft.get("trigger", revisit.get("reminder_trigger", "再次遇到类似情况时")),
                max_chars=160, key=f"reminder_trigger_{note_id}",
            )
            message = st.text_area(
                "留给自己的话", value=draft.get("message", revisit.get("small_step", "")), max_chars=600,
                key=f"reminder_message_{note_id}",
            )
            if st.form_submit_button("保存这条提示", type="primary"):
                if not trigger.strip() or not message.strip():
                    st.warning("写下适用情境和想留给自己的话，再保存。")
                else:
                    reflection["note_draft"] = {"trigger": trigger.strip(), "message": message.strip()}
                    now = datetime.now(ZoneInfo("Asia/Shanghai")).isoformat()
                    note = {
                        "id": note_id,
                        "created_at": reflection.get("note_created_at", now), "updated_at": now,
                        "trigger": trigger.strip(), "message": message.strip(),
                        "original_question": round_data["original"], "question": round_data["question"],
                        "original_reading": reading["summary"], "experience": reflection["experience"],
                        "understanding": revisit.get("in_context") or revisit.get("new_detail", ""),
                    }
                    try:
                        save_note(path, note)
                    except (OSError, sqlite3.Error):
                        st.error("暂时无法保存提示。文字还在，可以稍后再试。")
                    else:
                        reflection["note_created_at"] = note["created_at"]
                        reflection["note_saved"] = True
        if reflection.get("note_saved"):
            st.success("已保存。以后可以从右上角「我的提示」找到它。")
    if st.button("这次先不用", key=f"reminder_skip_{note_id}", type="tertiary"):
        reflection["reminder_skipped"] = True
        st.rerun()


def validate_note_review(result):
    if result.get("applicability") not in ("适用", "需要调整", "暂不适用", "信息不足"):
        raise ValueError("这次回复缺少适用性判断，可以用原来的文字重试。")
    if any(not isinstance(result.get(key), str) or not result[key].strip() for key in ("reason", "next_step")):
        raise ValueError("这次回复还不完整，可以用原来的文字重试。")
    return {key: result[key].strip() for key in ("applicability", "reason", "next_step")}


def show_note_revisit(note, config, ask_model, show_error, prose):
    note_id = note["id"]
    state = st.session_state.setdefault("reminder_conversations", {}).setdefault(note_id, {})
    st.subheader("这次发生了什么？")
    st.caption("这条提示适不适合现在的情况，由你来判断。")
    with st.form(f"reminder_revisit_{note_id}"):
        experience = st.text_area("说说这次的情况", max_chars=900, key=f"reminder_context_{note_id}")
        st.caption("提交后，这次的描述和这条提示会发送给你配置的模型服务商。")
        if st.form_submit_button("一起看看这次能不能用", type="primary", disabled=not all(config)):
            if not experience.strip():
                st.warning("先说一点这次发生的事。")
            else:
                try:
                    with st.spinner("正在对照这次的情况……"):
                        result = ask_model(
                            config,
                            '用户再次遇到了某个情境，请判断他以前确认的提示是否适用。'
                            '只用这次描述和给定的旧经历，明确这次的相似处与不同处。'
                            '不要强行沿用旧建议，不推测未说过的动机。信息不足时写明缺少什么。'
                            'reason 用一到两句交代理由，next_step 给一个可选择的具体小动作或澄清问题。'
                            '返回 {"applicability":"适用/需要调整/暂不适用/信息不足",'
                            '"reason":"理由","next_step":"可选择的下一步"}。',
                            {"reminder": {key: note[key] for key in ("trigger", "message", "experience", "understanding")},
                             "current_experience": experience.strip()},
                        )
                        review = validate_note_review(result)
                except (requests.RequestException, ValueError) as error:
                    show_error(error)
                else:
                    state.update(experience=experience.strip(), review=review)
                    state.pop("decision", None)
    if not all(config):
        st.caption("打开右上角「设置」，填好模型后就可以一起聊。")
    if review := state.get("review"):
        with st.chat_message("user"):
            prose(state["experience"])
        with st.chat_message("assistant"):
            st.markdown(f"**{review['applicability']}**")
            prose(review["reason"])
            prose(review["next_step"])
        left, right = st.columns(2)
        if left.button("这次用得上", key=f"reminder_use_{note_id}"):
            state["decision"] = "这次用得上"
        if right.button("暂不采用", key=f"reminder_pass_{note_id}"):
            state["decision"] = "暂不采用"
        if state.get("decision"):
            st.caption(f"你这次的选择 · {state['decision']}")


def show_my_notes(path, config, ask_model, show_error, prose):
    st.subheader("我的提示")
    st.caption("回到自己留下的那句话，看看它和现在的情况有什么关系。")
    try:
        notes = read_notes(path)
    except (OSError, sqlite3.Error, ValueError):
        st.error("暂时打不开这台电脑上的提示，可以稍后再试。")
        return
    if not notes:
        st.info("这里还没有提示。聊完一次具体经历后，可以留下属于你的一句话。")
        return
    selected = st.session_state.get("reminder_selected")
    if selected:
        note = next((note for note in notes if note["id"] == selected), None)
        if note is None:
            st.session_state.pop("reminder_selected", None)
            st.rerun()
        if st.button("返回提示列表", type="tertiary"):
            st.session_state.pop("reminder_selected", None)
            st.rerun()
        with st.container(border=True, key="reminder_selected_card"):
            st.markdown(f"**{note['trigger']}**")
            prose(note["message"])
            with st.expander("这句话从哪里来"):
                st.caption("当时的问题")
                prose(note["original_question"])
                st.caption("你讲的经历")
                prose(note["experience"])
                st.caption("你确认过的理解")
                prose(note["understanding"])
        show_note_revisit(note, config, ask_model, show_error, prose)
        return
    for note in notes:
        with st.container(border=True, key=f"reminder_card_{note['id']}"):
            st.caption(note["created_at"][:10])
            st.markdown(f"**{note['trigger']}**")
            prose(note["message"])
            if st.button("我又遇到类似情况", key=f"reminder_open_{note['id']}"):
                st.session_state["reminder_selected"] = note["id"]
                st.rerun()
