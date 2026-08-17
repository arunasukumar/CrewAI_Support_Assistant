import streamlit as st
from datetime import datetime, date
from textwrap import dedent

try:
    # Your real CrewAI backend (app.py). run_support_assistant() there
    # returns a 3-tuple: (answer_1, answer_2, error). error is "" on
    # success, or a user-safe message on failure.
    from app import run_support_assistant
except Exception:
    # Fallback stub so the UI can still run standalone if app.py isn't
    # present or fails to import (e.g. missing .env keys). Mirrors the
    # same 3-value return signature as the real function.
    def run_support_assistant(prompt: str):
        answer_1 = f"(Support Assistant stub) I don't have a live backend connected yet, but here's a placeholder answer for: '{prompt}'."
        answer_2 = f"(Research Agent stub) Web research would appear here for: '{prompt}'."
        return answer_1, answer_2, ""


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Support AI",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# SESSION STATE
# ============================================================

if "conversations" not in st.session_state:
    st.session_state.conversations = []          # list of {title, messages, created}

if "current_chat" not in st.session_state:
    st.session_state.current_chat = []

if "active_chat" not in st.session_state:
    st.session_state.active_chat = None

if "show_search" not in st.session_state:
    st.session_state.show_search = False


# ============================================================
# COLORS
# ============================================================

RED = "#F5222D"
RED_DARK = "#D91E2B"
RED_LIGHT = "#FFF1F2"
RED_PALE = "#FFF7F7"

TEXT = "#172033"
TEXT_SECONDARY = "#5D6678"
TEXT_LIGHT = "#8B94A7"

WHITE = "#FFFFFF"
BORDER = "#E8EAF0"
BG = "#FAFAFC"


# ============================================================
# HTML HELPER  (fixes the "code block" rendering bug)
# ============================================================
# Streamlit's markdown parser treats 4+ leading spaces as a code block.
# Any HTML string built inside a nested `with`/`for` block picks up
# Python indentation, which was silently turning every <div> into a
# literal code block (this was the bug in the screenshot).
# render() strips that indentation before handing HTML to st.markdown.

def render(html: str):
    st.markdown(dedent(html).strip(), unsafe_allow_html=True)


# ============================================================
# CSS
# ============================================================

render(f"""
<style>

    .stApp {{
        background: {BG};
        color: {TEXT};
    }}

    html, body, [class*="css"] {{
        font-family:
            -apple-system,
            BlinkMacSystemFont,
            "Segoe UI",
            Roboto,
            Helvetica,
            Arial,
            sans-serif;
    }}

    .block-container {{
        padding-top: 24px;
        padding-bottom: 150px;
        max-width: 1500px;
    }}

    /* VISIBLE SCROLLBARS (Chrome / Safari / Edge) */

    ::-webkit-scrollbar {{
        width: 12px;
        height: 12px;
    }}

    ::-webkit-scrollbar-track {{
        background: {BG};
    }}

    ::-webkit-scrollbar-thumb {{
        background-color: #C9CEDB;
        border-radius: 8px;
        border: 3px solid {BG};
    }}

    ::-webkit-scrollbar-thumb:hover {{
        background-color: {RED};
    }}

    section[data-testid="stSidebar"] ::-webkit-scrollbar-track {{
        background: {WHITE};
    }}

    section[data-testid="stSidebar"] ::-webkit-scrollbar-thumb {{
        border-color: {WHITE};
    }}

    /* VISIBLE SCROLLBARS (Firefox) */

    * {{
        scrollbar-width: thin;
        scrollbar-color: #C9CEDB {BG};
    }}

    html {{
        overflow-y: scroll;
    }}

    /* SIDEBAR */

    section[data-testid="stSidebar"] {{
        background: {WHITE};
        border-right: 1px solid {BORDER};
    }}

    section[data-testid="stSidebar"] > div {{
        padding-top: 28px;
    }}

    .brand-row {{
        display: flex;
        align-items: center;
        gap: 14px;
        margin-bottom: 24px;
    }}

    .brand-icon {{
        width: 56px;
        height: 56px;
        border-radius: 14px;
        background: {RED};
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 28px;
        box-shadow: 0 8px 20px rgba(245,34,45,0.20);
    }}

    .brand-title {{
        font-size: 25px;
        font-weight: 800;
        color: {TEXT};
        line-height: 1.1;
    }}

    .brand-subtitle {{
        font-size: 13px;
        color: {TEXT_SECONDARY};
        margin-top: 5px;
    }}

    .sidebar-heading {{
        font-size: 14px;
        font-weight: 800;
        color: {RED};
        margin-top: 28px;
        margin-bottom: 12px;
        text-transform: uppercase;
        letter-spacing: 0.3px;
    }}

    .sidebar-section-row {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-top: 26px;
        margin-bottom: 6px;
    }}

    .sidebar-section-title {{
        font-size: 15px;
        font-weight: 800;
        color: {TEXT};
    }}

    .chat-group-label {{
        font-size: 11px;
        font-weight: 800;
        color: {TEXT_LIGHT};
        text-transform: uppercase;
        letter-spacing: 0.4px;
        margin-top: 14px;
        margin-bottom: 4px;
    }}

    .workflow-card {{
        border: 1px solid {BORDER};
        background: {WHITE};
        border-radius: 11px;
        padding: 12px;
        margin-bottom: 8px;
    }}

    .workflow-row {{
        display: flex;
        align-items: flex-start;
        gap: 10px;
    }}

    .workflow-number {{
        min-width: 21px;
        height: 21px;
        border-radius: 50%;
        background: {RED};
        color: white;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 11px;
        font-weight: 800;
    }}

    .workflow-icon {{
        font-size: 21px;
        line-height: 1;
    }}

    .workflow-name {{
        font-size: 13px;
        font-weight: 800;
        color: {TEXT};
    }}

    .workflow-description {{
        font-size: 11px;
        color: {TEXT_SECONDARY};
        margin-top: 5px;
        line-height: 1.45;
    }}

    .system-card {{
        border: 1px solid {BORDER};
        background: {WHITE};
        border-radius: 10px;
        padding: 11px 12px;
        margin-bottom: 8px;
    }}

    .system-name {{
        font-size: 12px;
        font-weight: 800;
        color: {TEXT};
    }}

    .system-description {{
        font-size: 10px;
        color: {TEXT_SECONDARY};
        margin-top: 4px;
    }}

    .powered {{
        margin-top: 22px;
        padding: 12px 4px;
        font-size: 11px;
        color: {TEXT_SECONDARY};
        line-height: 1.5;
    }}

    /* BUTTONS */

    .stButton > button {{
        border-radius: 9px;
        border: 1px solid {BORDER};
        background: {WHITE};
        color: {TEXT};
        font-weight: 600;
        min-height: 42px;
    }}

    .stButton > button:hover {{
        border-color: {RED};
        color: {RED};
        background: {RED_PALE};
    }}

    .new-chat-button .stButton > button {{
        background: {RED};
        color: white;
        border: 1px solid {RED};
        font-weight: 800;
        height: 44px;
    }}

    .new-chat-button .stButton > button:hover {{
        background: {RED_DARK};
        color: white;
        border-color: {RED_DARK};
    }}

    .chat-item .stButton > button {{
        text-align: left;
        justify-content: flex-start;
        min-height: 36px;
        font-weight: 600;
        font-size: 13px;
        padding: 6px 10px;
    }}

    .chat-item-active .stButton > button {{
        background: {RED_PALE};
        border-color: {RED};
        color: {RED};
    }}

    .search-toggle .stButton > button {{
        min-height: 34px;
        padding: 4px 10px;
    }}

    /* MAIN HERO */

    .hero {{
        background:
            radial-gradient(
                ellipse at 80% 100%,
                rgba(245,34,45,0.14),
                transparent 55%
            ),
            linear-gradient(
                135deg,
                #FFFFFF 0%,
                #FFFFFF 60%,
                #FFF5F5 100%
            );

        border: 1px solid {BORDER};
        border-radius: 16px;
        padding: 24px 28px;
        min-height: 135px;
        box-shadow: 0 4px 18px rgba(20,30,50,0.04);
    }}

    .hero-inner {{
        display: flex;
        align-items: center;
        justify-content: space-between;
    }}

    .hero-left {{
        display: flex;
        align-items: center;
        gap: 18px;
    }}

    .hero-icon {{
        width: 78px;
        height: 78px;
        border-radius: 50%;
        background: {RED};
        color: white;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 39px;
        box-shadow: 0 8px 20px rgba(245,34,45,0.20);
    }}

    .hero-title {{
        font-size: 30px;
        font-weight: 800;
        color: {TEXT};
        line-height: 1.1;
    }}

    .hero-subtitle {{
        font-size: 16px;
        color: {TEXT_SECONDARY};
        margin-top: 6px;
    }}

    .online-pill {{
        background: white;
        border: 1px solid {BORDER};
        border-radius: 30px;
        padding: 9px 17px;
        color: {TEXT};
        font-size: 13px;
        font-weight: 600;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    }}

    .online-dot {{
        display: inline-block;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #16C784;
        margin-right: 7px;
    }}

    /* HOW IT WORKS
       Styled on the actual Streamlit container (via st.container(key=...))
       instead of a raw <div> opened/closed across separate st.markdown()
       calls. Each st.markdown() call renders as its own isolated DOM
       block in Streamlit, so a <div> opened in one call and closed in
       another never actually wraps the content in between — it just
       renders as an empty box with whatever background/min-height it
       was given. Using st.container(key=...) gives us a real DOM parent
       (class "st-key-how_card") that genuinely contains its children.
    */

    .st-key-how_card {{
        background: {WHITE};
        border: 1px solid {BORDER};
        border-radius: 16px;
        padding: 22px 26px;
        margin-top: 18px;
        box-shadow: 0 4px 18px rgba(20,30,50,0.04);
    }}

    .section-title {{
        font-size: 19px;
        font-weight: 800;
        color: {RED};
        margin-bottom: 20px;
    }}

    .how-step {{
        min-height: 120px;
    }}

    .how-icon {{
        width: 74px;
        height: 74px;
        border-radius: 50%;
        background: #FFF0F1;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 37px;
        margin-bottom: 12px;
    }}

    .how-number {{
        font-size: 14px;
        font-weight: 800;
        color: {TEXT};
    }}

    .how-name {{
        font-size: 14px;
        font-weight: 800;
        color: {TEXT};
        margin-top: 8px;
    }}

    .how-description {{
        font-size: 13px;
        color: {TEXT_SECONDARY};
        line-height: 1.45;
        margin-top: 5px;
        max-width: 210px;
    }}

    .arrow {{
        font-size: 32px;
        color: #A0A7B5;
        text-align: center;
        padding-top: 25px;
    }}

    /* CHAT AREA — same fix, styled via st.container(key="chat_card") */

    .st-key-chat_card {{
        background: {WHITE};
        border: 1px solid {BORDER};
        border-radius: 16px;
        margin-top: 18px;
        padding: 24px;
        min-height: 320px;
        box-shadow: 0 4px 18px rgba(20,30,50,0.04);
    }}

    .user-message {{
        margin-left: auto;
        max-width: 420px;
        background: #FFF0F1;
        border: 1px solid #FFDADD;
        border-radius: 14px;
        padding: 14px 17px;
        margin-bottom: 24px;
    }}

    .user-label {{
        color: {RED};
        font-weight: 800;
        font-size: 13px;
    }}

    .user-text {{
        color: {TEXT};
        font-size: 15px;
        margin-top: 8px;
        line-height: 1.5;
    }}

    .user-time {{
        color: {TEXT_LIGHT};
        font-size: 11px;
        text-align: right;
        margin-top: 8px;
    }}

    .agent-message {{
        display: flex;
        gap: 14px;
        margin-bottom: 18px;
    }}

    .agent-avatar {{
        width: 52px;
        height: 52px;
        min-width: 52px;
        border-radius: 50%;
        background: #FFF0F1;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 25px;
    }}

    .agent-box {{
        border: 1px solid {BORDER};
        border-radius: 14px;
        padding: 15px 18px;
        flex: 1;
        background: white;
    }}

    .agent-name {{
        color: {RED};
        font-weight: 800;
        font-size: 14px;
    }}

    .agent-text {{
        color: {TEXT};
        font-size: 15px;
        line-height: 1.65;
        margin-top: 10px;
    }}

    .agent-time {{
        color: {TEXT_LIGHT};
        font-size: 11px;
        text-align: right;
        margin-top: 7px;
    }}

    /* EMPTY CHAT */

    .empty-chat {{
        text-align: center;
        padding: 55px 20px;
        color: {TEXT_SECONDARY};
    }}

    .empty-icon {{
        font-size: 42px;
        margin-bottom: 12px;
    }}

    .empty-title {{
        color: {TEXT};
        font-size: 20px;
        font-weight: 800;
    }}

    .empty-text {{
        font-size: 14px;
        margin-top: 7px;
    }}

    /* INPUT
       Recent Streamlit versions wrap st.chat_input in its own floating
       "bottom" container (stBottomBlockContainer / stBottom) that ships
       with a theme-aware (often dark) background and a narrow, centered
       width — that's what was showing as a tiny dark pill. We override
       every layer of that wrapper so the bar spans the full content
       width like a normal chat app input, and force our light theme
       regardless of OS dark-mode.
    */

    [data-testid="stBottom"] {{
        background: transparent !important;
    }}

    [data-testid="stBottom"] > div {{
        background: transparent !important;
    }}

    [data-testid="stBottomBlockContainer"] {{
        background: #FFFFFF !important;
        border-top: 1px solid {BORDER};
        padding: 16px 5% 20px 5% !important;
        max-width: 100% !important;
    }}

    [data-testid="stChatInput"] {{
        width: 100% !important;
        max-width: 1500px !important;
        margin: 0 auto !important;
    }}

    [data-testid="stChatInput"] > div {{
        width: 100% !important;
        max-width: 100% !important;
        background: #FFFFFF !important;
        border: 1px solid {BORDER} !important;
        border-radius: 14px !important;
        box-shadow: 0 2px 10px rgba(20,30,50,0.05) !important;
        padding: 4px 6px !important;
    }}

    [data-testid="stChatInput"] textarea {{
        width: 100% !important;
        color: {TEXT} !important;
        background: transparent !important;
        border: none !important;
        font-size: 15px !important;
        min-height: 48px !important;
    }}

    [data-testid="stChatInput"] textarea::placeholder {{
        color: #8992A5 !important;
    }}

    [data-testid="stChatInput"] button {{
        background: {RED} !important;
        border: none !important;
        border-radius: 10px !important;
    }}

    [data-testid="stChatInput"] button:hover {{
        background: {RED_DARK} !important;
    }}

    [data-testid="stChatInput"] button svg {{
        fill: white !important;
    }}

    /* SEARCH */

    .stTextInput input {{
        color: {TEXT} !important;
        background: white !important;
        border: 1px solid {BORDER} !important;
        border-radius: 9px !important;
    }}

    .stTextInput input::placeholder {{
        color: #8992A5 !important;
    }}

    /* REMOVE STREAMLIT DECORATIONS */

    #MainMenu {{
        visibility: hidden;
    }}

    footer {{
        visibility: hidden;
    }}

</style>
""")


# ============================================================
# HELPERS
# ============================================================

def group_label_for(created: datetime) -> str:
    d = created.date()
    today = date.today()
    diff = (today - d).days
    if diff == 0:
        return "Today"
    if diff == 1:
        return "Yesterday"
    return created.strftime("%b %d, %Y")


def start_new_chat():
    st.session_state.current_chat = []
    st.session_state.active_chat = None


def open_chat(idx: int):
    st.session_state.current_chat = st.session_state.conversations[idx]["messages"]
    st.session_state.active_chat = idx


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    render("""
    <div class="brand-row">
        <div class="brand-icon">💬</div>
        <div>
            <div class="brand-title">Support AI</div>
            <div class="brand-subtitle">AI-Powered Support</div>
        </div>
    </div>
    """)

    st.markdown('<div class="new-chat-button">', unsafe_allow_html=True)
    if st.button("＋  New Conversation", use_container_width=True, key="new_conversation"):
        start_new_chat()
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    # --------------------------------------------------------
    # CHATS
    # --------------------------------------------------------

    header_col, icon_col = st.columns([5, 1])
    with header_col:
        render('<div class="sidebar-section-title" style="margin-top:26px;">Chats</div>')
    with icon_col:
        st.markdown('<div class="search-toggle" style="margin-top:20px;">', unsafe_allow_html=True)
        if st.button("🔍", key="toggle_search"):
            st.session_state.show_search = not st.session_state.show_search
        st.markdown("</div>", unsafe_allow_html=True)

    search = ""
    if st.session_state.show_search:
        search = st.text_input(
            "Search conversations",
            placeholder="Search conversations...",
            label_visibility="collapsed"
        )

    filtered = list(enumerate(st.session_state.conversations))
    if search:
        filtered = [(i, c) for i, c in filtered if search.lower() in c["title"].lower()]

    # newest first
    filtered = sorted(filtered, key=lambda ic: ic[1]["created"], reverse=True)

    if filtered:
        last_group = None
        shown = filtered[:6]  # keep sidebar compact, like the reference UI

        for idx, conversation in shown:
            group = group_label_for(conversation["created"])
            if group != last_group:
                render(f'<div class="chat-group-label">{group}</div>')
                last_group = group

            title = conversation["title"] or "New chat"
            timestamp = conversation["created"].strftime("%I:%M %p").lstrip("0")
            is_active = (st.session_state.active_chat == idx)

            row_class = "chat-item-active" if is_active else "chat-item"
            st.markdown(f'<div class="{row_class}">', unsafe_allow_html=True)
            label_col, time_col = st.columns([4, 1.3])
            with label_col:
                if st.button(f"💬  {title}", key=f"conversation_{idx}", use_container_width=True):
                    open_chat(idx)
                    st.rerun()
            with time_col:
                render(f'<div style="font-size:11px;color:{TEXT_LIGHT};padding-top:10px;">{timestamp}</div>')
            st.markdown("</div>", unsafe_allow_html=True)

        if len(filtered) > len(shown):
            st.caption(f"+ {len(filtered) - len(shown)} more — view all conversations")
    else:
        st.caption("No previous conversations")

    # --------------------------------------------------------
    # AI WORKFLOW
    # --------------------------------------------------------

    render('<div class="sidebar-heading">AI WORKFLOW</div>')

    render("""
    <div class="workflow-card">
        <div class="workflow-row">
            <div class="workflow-number">1</div>
            <div class="workflow-icon">🤖</div>
            <div>
                <div class="workflow-name">Support Assistant</div>
                <div class="workflow-description">Answers using internal knowledge</div>
            </div>
        </div>
    </div>

    <div class="workflow-card">
        <div class="workflow-row">
            <div class="workflow-number">2</div>
            <div class="workflow-icon">🔍</div>
            <div>
                <div class="workflow-name">Research Agent</div>
                <div class="workflow-description">Searches the web using Serper</div>
            </div>
        </div>
    </div>

    <div class="workflow-card">
        <div class="workflow-row">
            <div class="workflow-number">3</div>
            <div class="workflow-icon">📄</div>
            <div>
                <div class="workflow-name">Entry Agent</div>
                <div class="workflow-description">Records the query and both answers</div>
            </div>
        </div>
    </div>
    """)

    # --------------------------------------------------------
    # SYSTEM
    # --------------------------------------------------------

    render('<div class="sidebar-heading">SYSTEM</div>')

    render("""
    <div class="system-card">
        <div class="system-name">🧠 Memory</div>
        <div class="system-description">User queries only</div>
    </div>

    <div class="system-card">
        <div class="system-name">🌐 Web Research</div>
        <div class="system-description">Serper search enabled</div>
    </div>

    <div class="system-card">
        <div class="system-name">🗄️ Entry Logging</div>
        <div class="system-description">Interactions recorded</div>
    </div>

    <div class="powered">
        ❤️ Powered by CrewAI<br>
        Sequential Multi-Agent System
    </div>
    """)


# ============================================================
# HERO
# ============================================================

render("""
<div class="hero">
    <div class="hero-inner">
        <div class="hero-left">
            <div class="hero-icon">🤖</div>
            <div>
                <div class="hero-title">Support Assistant</div>
                <div class="hero-subtitle">AI-Powered Customer Support</div>
            </div>
        </div>
        <div class="online-pill">
            <span class="online-dot"></span>
            Online
        </div>
    </div>
</div>
""")


# ============================================================
# HOW IT WORKS
# ============================================================

with st.container(key="how_card"):
    render('<div class="section-title">How It Works</div>')

    col1, arrow1, col2, arrow2, col3 = st.columns([3, 0.7, 3, 0.7, 3])

    with col1:
        render("""
        <div class="how-step">
            <div class="how-icon">🤖</div>
            <div class="how-number">1. Answer</div>
            <div class="how-name">Support Assistant</div>
            <div class="how-description">Provides intelligent answers from knowledge</div>
        </div>
        """)

    with arrow1:
        render('<div class="arrow">→</div>')

    with col2:
        render("""
        <div class="how-step">
            <div class="how-icon">🔍</div>
            <div class="how-number">2. Research</div>
            <div class="how-name">Research Agent</div>
            <div class="how-description">Searches the web for latest and relevant info</div>
        </div>
        """)

    with arrow2:
        render('<div class="arrow">→</div>')

    with col3:
        render("""
        <div class="how-step">
            <div class="how-icon">📄</div>
            <div class="how-number">3. Record</div>
            <div class="how-name">Entry Agent</div>
            <div class="how-description">Records the query and both answers</div>
        </div>
        """)


# ============================================================
# CHAT AREA
# ============================================================

with st.container(key="chat_card"):

    if not st.session_state.current_chat:
        render("""
        <div class="empty-chat">
            <div class="empty-icon">💬</div>
            <div class="empty-title">Welcome to Support AI</div>
            <div class="empty-text">
                Ask a question below and our AI agents will
                answer, research and record it.
            </div>
        </div>
        """)
    else:
        for message in st.session_state.current_chat:

            if message["role"] == "user":
                render(f"""
                <div class="user-message">
                    <div class="user-label">You</div>
                    <div class="user-text">{message["content"]}</div>
                    <div class="user-time">{message["time"]}</div>
                </div>
                """)

            elif message["role"] == "assistant":
                render(f"""
                <div class="agent-message">
                    <div class="agent-avatar">🤖</div>
                    <div class="agent-box">
                        <div class="agent-name">Support Assistant</div>
                        <div class="agent-text">{message["content"]}</div>
                        <div class="agent-time">{message["time"]}</div>
                    </div>
                </div>
                """)

            elif message["role"] == "research":
                render(f"""
                <div class="agent-message">
                    <div class="agent-avatar">🔍</div>
                    <div class="agent-box">
                        <div class="agent-name">Research Agent</div>
                        <div class="agent-text">{message["content"]}</div>
                        <div class="agent-time">{message["time"]}</div>
                    </div>
                </div>
                """)




# ============================================================
# CHAT INPUT
# ============================================================

prompt = st.chat_input("Ask Support AI anything...")


# ============================================================
# PROCESS QUESTION
# ============================================================

if prompt:

    now = datetime.now().strftime("%I:%M %p")

    user_message = {"role": "user", "content": prompt, "time": now}
    st.session_state.current_chat.append(user_message)

    with st.spinner("Support AI is working..."):
        try:
            answer_1, answer_2, error = run_support_assistant(prompt)
        except Exception:
            # Backend raised something app.py's own try/except didn't
            # catch (e.g. import-time failure). Roll back the user
            # message we optimistically added and stop cleanly.
            st.session_state.current_chat.pop()
            st.error("Unable to process the query. Please try again.")
            st.stop()

    if error:
        # app.py already returns a user-safe message here (it swallows
        # the raw CrewAI/OpenAI/Serper traceback on purpose).
        st.session_state.current_chat.pop()
        st.error(error)
        st.stop()

    answer_1 = str(answer_1)
    answer_2 = str(answer_2)

    st.session_state.current_chat.append({
        "role": "assistant",
        "content": answer_1,
        "time": datetime.now().strftime("%I:%M %p")
    })

    st.session_state.current_chat.append({
        "role": "research",
        "content": answer_2,
        "time": datetime.now().strftime("%I:%M %p")
    })

    # --------------------------------------------------------
    # SAVE / UPDATE CONVERSATION
    # --------------------------------------------------------

    if st.session_state.active_chat is None:
        title = prompt[:40]
        conversation = {
            "title": title,
            "messages": list(st.session_state.current_chat),
            "created": datetime.now(),
        }
        st.session_state.conversations.append(conversation)
        st.session_state.active_chat = len(st.session_state.conversations) - 1
    else:
        idx = st.session_state.active_chat
        st.session_state.conversations[idx]["messages"] = list(st.session_state.current_chat)

    st.rerun()