import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import streamlit as st


# ---------- Page ----------
st.set_page_config(page_title="KFC Coupon ChatBot", page_icon="🍗", layout="wide")
st.title("🍗 KFC 優惠券 Chat Viewer")
st.caption("輸入指令後才顯示內容（目前不做推薦）")


# ---------- Data ----------
@st.cache_data(show_spinner=False)
def load_coupons(path: str) -> List[Dict[str, Any]]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"找不到檔案：{path}")
    raw = json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("coupons.json 最外層必須是 list")
    return raw


COUPONS_PATH = st.sidebar.text_input("coupons.json 路徑", value="coupons.json")
try:
    COUPONS = load_coupons(COUPONS_PATH)
except Exception as e:
    st.error(str(e))
    st.stop()

COUPON_BY_CODE = {str(c.get("code", "")).strip(): c for c in COUPONS}


# ---------- Helpers ----------
def render_coupon(c: Dict[str, Any]) -> None:
    cols = st.columns([1, 3])
    with cols[0]:
        if c.get("img"):
            st.image(c["img"], use_container_width=True)
    with cols[1]:
        st.subheader(f"{c.get('code','')} / {c.get('fcode','')}")
        st.markdown(
            f"""
            - **價格**：${c.get("price","")}
            - **分類**：{c.get("category","")}
            - **內容**：{c.get("items_raw","")}
            """
        )


def parse_command(text: str) -> Tuple[str, Optional[str]]:
    t = text.strip()
    if not t:
        return ("empty", None)

    low = t.lower()

    if low in ("help", "h", "?"):
        return ("help", None)

    if low in ("list", "ls", "all"):
        return ("list", None)

    if low.startswith("show "):
        code = t.split(" ", 1)[1].strip()
        return ("show", code)

    if low in ("clear", "cls"):
        return ("clear", None)

    return ("unknown", t)


def assistant_help() -> str:
    return (
        "可用指令：\n"
        "- `list`：列出全部優惠券\n"
        "- `show <code>`：只顯示指定優惠券（例如 `show 50480`）\n"
        "- `clear`：清空對話\n"
        "- `help`：顯示這份說明"
    )


# ---------- Chat State ----------
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "輸入 `help` 看指令。你打 `list` 我才會把優惠券內容列出來。"}
    ]


# ---------- Render Chat History (text only) ----------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])


# ---------- User Input ----------
user_text = st.chat_input("例如：help / list / show 50480 / clear")
if user_text:
    cmd, arg = parse_command(user_text)

    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_text})
    with st.chat_message("user"):
        st.write(user_text)

    # Handle commands
    if cmd == "clear":
        st.session_state.messages = [
            {"role": "assistant", "content": "已清空。輸入 `help` 看指令。"}
        ]
        st.rerun()

    with st.chat_message("assistant"):
        if cmd == "help":
            txt = assistant_help()
            st.write(txt)
            st.session_state.messages.append({"role": "assistant", "content": txt})

        elif cmd == "list":
            txt = f"共 {len(COUPONS)} 筆優惠券，以下開始列出："
            st.write(txt)
            st.session_state.messages.append({"role": "assistant", "content": txt})

            # Render coupons (UI content only appears after user command)
            for c in COUPONS:
                render_coupon(c)
                st.divider()

        elif cmd == "show":
            code = (arg or "").strip()
            c = COUPON_BY_CODE.get(code)
            if not c:
                txt = f"找不到 code = {code} 的優惠券。你可以先輸入 `list` 看全部。"
                st.write(txt)
                st.session_state.messages.append({"role": "assistant", "content": txt})
            else:
                txt = f"顯示優惠券 {code}："
                st.write(txt)
                st.session_state.messages.append({"role": "assistant", "content": txt})
                render_coupon(c)

        else:
            txt = "我目前只支援指令模式。輸入 `help` 看可用指令。"
            st.write(txt)
            st.session_state.messages.append({"role": "assistant", "content": txt})
