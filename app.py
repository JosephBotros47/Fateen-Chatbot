"""
Fateen - Streamlit Frontend
---------------------------
Run:
    pip install streamlit pandas scikit-learn requests
    streamlit run streamlit.py

Place isaa.db in the same folder as this file, or set:
    FATEEN_DB_PATH=/path/to/isaa.db

Optional REST backend:
    BACKEND_API_URL=https://your-backend.example.com/chat

The local SQLite + TF-IDF implementation follows chatbot.ipynb:
- courses, faqs, question_variants
- TfidfVectorizer(stop_words="english")
- cosine similarity
- THRESHOLD=0.30, MARGIN=0.10
"""

from __future__ import annotations

import os
import re
import sqlite3
from pathlib import Path
from typing import Optional, Any

import requests
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ----------------------------- Configuration -----------------------------

APP_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("FATEEN_DB_PATH", str(APP_DIR / "isaa.db")))
BACKEND_API_URL = os.getenv("BACKEND_API_URL", "").strip()
THRESHOLD = 0.30
MARGIN = 0.10
MAX_MESSAGES = 40

FALLBACK = (
    "آسف، أقدر أساعدك في الأسئلة المتعلقة بالمقررات والأماكن والإجراءات "
    "والمعلومات الجامعية المتاحة في قاعدة البيانات."
)
CLARIFY = "السؤال محتمل يكون مرتبط بأكثر من موضوع. ممكن توضح سؤالك أو تكتب كود المادة؟"
WELCOME = "أهلاً بيك! أنا فطين، مساعدك الجامعي. اسألني عن الكورسات أو الأماكن أو الإجراءات الجامعية."


# ----------------------------- Page setup ---------------------------------

st.set_page_config(
    page_title="Fateen | المساعد الجامعي",
    page_icon="🎓",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap');

    :root {
        --fateen-bg: #F6F8FC;
        --fateen-card: #FFFFFF;
        --fateen-ink: #17243A;
        --fateen-muted: #758198;
        --fateen-primary: #3157D5;
        --fateen-primary-dark: #2444B5;
        --fateen-border: #E7EBF3;
    }

    html, body, [class*="css"] {
        font-family: 'Cairo', sans-serif !important;
    }

    .stApp {
        background: var(--fateen-bg);
        color: var(--fateen-ink);
    }

    #MainMenu, footer, header { visibility: hidden; }

    .block-container {
        max-width: 820px;
        padding-top: 1.1rem;
        padding-bottom: 6rem;
    }

    .fateen-header {
        display: flex;
        align-items: center;
        gap: 13px;
        background: white;
        border: 1px solid var(--fateen-border);
        border-radius: 22px;
        padding: 15px 17px;
        margin-bottom: 16px;
        box-shadow: 0 5px 22px rgba(28, 47, 89, .045);
        direction: rtl;
    }

    .fateen-avatar {
        width: 54px;
        height: 54px;
        border-radius: 17px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        font-size: 29px;
        background: linear-gradient(145deg, #E8EEFF, #DDE6FF);
    }

    .fateen-brand { flex: 1; text-align: right; }
    .fateen-brand h2 {
        font-size: 21px;
        line-height: 1.3;
        margin: 0;
        color: var(--fateen-ink);
        font-weight: 800;
    }
    .fateen-brand p {
        margin: 3px 0 0;
        font-size: 12px;
        color: var(--fateen-muted);
    }

    .online-pill {
        background: #E9F8F0;
        color: #18844E;
        padding: 5px 10px;
        border-radius: 30px;
        font-size: 11px;
        white-space: nowrap;
        font-weight: 700;
    }

    .intro-card {
        background: linear-gradient(135deg, #3157D5, #5278ED);
        border-radius: 22px;
        padding: 20px;
        color: white;
        margin: 12px 0 18px;
        direction: rtl;
        box-shadow: 0 10px 25px rgba(49, 87, 213, .15);
    }
    .intro-card h3 { margin: 0 0 7px; font-size: 19px; font-weight: 800; }
    .intro-card p { margin: 0; font-size: 13px; line-height: 1.9; opacity: .94; }

    .section-label {
        direction: rtl;
        text-align: right;
        color: #65728A;
        font-size: 13px;
        font-weight: 700;
        margin: 18px 2px 9px;
    }

    div[data-testid="stChatMessage"] {
        border: 1px solid var(--fateen-border);
        border-radius: 18px;
        padding: 12px 14px;
        background: white;
        box-shadow: 0 3px 12px rgba(28, 47, 89, .025);
    }

    div[data-testid="stChatMessage"] p {
        direction: rtl;
        text-align: right;
        line-height: 1.9;
        font-size: 14px;
    }

    .stChatInput textarea {
        direction: rtl !important;
        text-align: right !important;
        font-family: 'Cairo', sans-serif !important;
    }

    .stButton > button {
        border-radius: 14px;
        border: 1px solid var(--fateen-border);
        background: white;
        color: #34435D;
        min-height: 42px;
        font-family: 'Cairo', sans-serif;
        font-size: 12px;
        font-weight: 600;
        width: 100%;
        transition: all .18s ease;
    }
    .stButton > button:hover {
        border-color: var(--fateen-primary);
        color: var(--fateen-primary);
        background: #F7F9FF;
    }

    [data-testid="stSidebar"] {
        background: white;
    }

    @media (max-width: 600px) {
        .block-container { padding: .65rem .75rem 5rem; }
        .fateen-header { padding: 12px; border-radius: 18px; }
        .fateen-avatar { width: 48px; height: 48px; }
        .fateen-brand h2 { font-size: 19px; }
        .intro-card { padding: 17px; border-radius: 18px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ----------------------------- Database layer -----------------------------

def get_connection() -> sqlite3.Connection:
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"لم يتم العثور على قاعدة البيانات: {DB_PATH}. "
            "ضع isaa.db بجوار streamlit.py أو عيّن FATEEN_DB_PATH."
        )
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def check_schema(conn: sqlite3.Connection) -> None:
    existing = {
        row[0] for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
    }
    required = {"courses", "faqs", "question_variants"}
    missing = required - existing
    if missing:
        raise RuntimeError(
            "قاعدة البيانات لا تحتوي على الجداول المطلوبة: " + ", ".join(sorted(missing))
        )


@st.cache_resource(show_spinner=False)
def build_search_index(db_path: str, db_mtime: float):
    """Build the same TF-IDF index used in chatbot.ipynb."""
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    check_schema(conn)

    rows = conn.execute(
        """
        SELECT faq_id, canonical_question FROM faqs
        UNION ALL
        SELECT faq_id, variant_text FROM question_variants
        """
    ).fetchall()

    if not rows:
        conn.close()
        raise RuntimeError("جدول الأسئلة فارغ. أضف الأسئلة إلى faqs وquestion_variants.")

    faq_ids = [row[0] for row in rows]
    texts = [row[1] or "" for row in rows]

    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform(texts)
    conn.close()
    return vectorizer, matrix, faq_ids


def score_faqs(question: str, vectorizer, matrix, faq_ids, allowed=None):
    question_vector = vectorizer.transform([question])
    scores = cosine_similarity(question_vector, matrix)[0]
    best = {}
    for i, faq_id in enumerate(faq_ids):
        if allowed is not None and faq_id not in allowed:
            continue
        if faq_id not in best or scores[i] > best[faq_id]:
            best[faq_id] = float(scores[i])
    return best


def top_two(best):
    first_id, first_score, second_score = None, 0.0, 0.0
    for faq_id, score in best.items():
        if score > first_score:
            second_score = first_score
            first_id, first_score = faq_id, score
        elif score > second_score:
            second_score = score
    return first_id, first_score, second_score


def find_course_codes(text: str):
    found = re.findall(r"[a-z]{2,4} ?[0-9]{3}", text.lower())
    return [code.replace(" ", "").upper() for code in found]


def answer_from_database(question: str) -> str:
    conn = get_connection()
    try:
        check_schema(conn)
        vectorizer, matrix, faq_ids = build_search_index(
            str(DB_PATH), DB_PATH.stat().st_mtime
        )

        if not question.strip():
            return "اكتب سؤالك الأول علشان أقدر أساعدك."

        allowed = None
        codes = find_course_codes(question)
        if codes:
            code = codes[0]
            row = conn.execute(
                "SELECT course_id FROM courses WHERE code = ?", (code,)
            ).fetchone()
            if row is None:
                return f"مش لاقي معلومات عن المادة {code} في قاعدة البيانات. راجع كود المادة."
            course_rows = conn.execute(
                "SELECT faq_id FROM faqs WHERE course_id = ?", (row[0],)
            ).fetchall()
            allowed = {r[0] for r in course_rows}

        best = score_faqs(question, vectorizer, matrix, faq_ids, allowed)
        first_id, first_score, second_score = top_two(best)

        if first_score < THRESHOLD:
            return FALLBACK
        if first_score - second_score < MARGIN:
            return CLARIFY

        row = conn.execute(
            "SELECT answer_text FROM faqs WHERE faq_id = ?", (first_id,)
        ).fetchone()
        if row is None or not row[0]:
            return "لقيت السؤال في قاعدة البيانات، لكن الإجابة غير متاحة حاليًا."
        return str(row[0])
    finally:
        conn.close()


# ----------------------------- API layer ----------------------------------

def get_answer(question: str) -> str:
    """
    If BACKEND_API_URL is configured, send the question to the REST backend.
    Expected JSON response: {"answer": "..."} or {"reply": "..."}.
    Otherwise use the SQLite/TF-IDF engine from chatbot.ipynb.
    """
    if BACKEND_API_URL:
        try:
            response = requests.post(
                BACKEND_API_URL,
                json={"question": question, "language": "auto", "project": "Fateen"},
                timeout=25,
            )
            response.raise_for_status()
            payload = response.json()
            answer = payload.get("answer") or payload.get("reply") or payload.get("response")
            if not answer:
                return "وصل الرد من الـ API لكن صيغة الإجابة غير معروفة. راجع شكل JSON في الـ Backend."
            return str(answer)
        except requests.RequestException as exc:
            st.warning(f"تعذر الاتصال بالـ API، هحاول أستخدم قاعدة البيانات المحلية. ({exc})")
        except ValueError:
            st.warning("الـ API لم يرجع JSON صالحًا، هحاول أستخدم قاعدة البيانات المحلية.")

    return answer_from_database(question)


# ----------------------------- Session state ------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": WELCOME}]

if "language" not in st.session_state:
    st.session_state.language = "العربية"

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# ----------------------------- Header -------------------------------------

st.markdown(
    """
    <div class="fateen-header">
        <div class="fateen-avatar">🎓</div>
        <div class="fateen-brand">
            <h2>فطين | Fateen</h2>
            <p>المساعد الجامعي الذكي</p>
        </div>
        <div class="online-pill">● متاح الآن</div>
    </div>
    <div class="intro-card">
        <h3>أهلاً بيك في فطين 👋</h3>
        <p>اسأل عن المواد الدراسية، الأكواد، الأماكن، والإجراءات الجامعية.
        هساعدك توصل للمعلومة من قاعدة بيانات الجامعة.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ----------------------------- Sidebar ------------------------------------

with st.sidebar:
    st.markdown("## 🎓 Fateen")
    st.caption("إعدادات المساعد الجامعي")
    st.selectbox("لغة الواجهة", ["العربية", "English"], key="language")
    st.divider()
    st.markdown("**مصدر الإجابات**")
    if BACKEND_API_URL:
        st.success("REST API متصل بالإعدادات")
    else:
        st.info("SQLite + TF-IDF محلي")
    st.caption(f"قاعدة البيانات: {DB_PATH.name}")
    st.divider()
    if st.button("مسح المحادثة", use_container_width=True):
        st.session_state.messages = [{"role": "assistant", "content": WELCOME}]
        st.rerun()
    st.caption("Fateen • University Assistant")


# ----------------------------- Suggested prompts -------------------------

st.markdown('<div class="section-label">جرّب تسأل فطين</div>', unsafe_allow_html=True)
suggestions = [
    "ما هي متطلبات المادة؟",
    "How many credit hours?",
    "Where is the AI lab?",
    "إزاي أسجل المواد؟",
]
cols = st.columns(2)
for i, suggestion in enumerate(suggestions):
    with cols[i % 2]:
        if st.button(suggestion, key=f"suggestion_{i}"):
            st.session_state.pending_question = suggestion


# ----------------------------- Chat history -------------------------------

st.markdown('<div class="section-label">المحادثة</div>', unsafe_allow_html=True)

for message in st.session_state.messages[-MAX_MESSAGES:]:
    avatar = "🎓" if message["role"] == "assistant" else "🙂"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])


# ----------------------------- Input + response ---------------------------

typed_question = st.chat_input("اكتب سؤالك هنا...")

question = st.session_state.pending_question or typed_question
if question:
    st.session_state.pending_question = None
    question = question.strip()

    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user", avatar="🙂"):
            st.markdown(question)

        with st.chat_message("assistant", avatar="🎓"):
            with st.spinner("فطين بيدوّر على الإجابة..."):
                try:
                    answer = get_answer(question)
                except FileNotFoundError as exc:
                    answer = f"**قاعدة البيانات غير موجودة**\n\n{exc}"
                except (sqlite3.Error, RuntimeError, ValueError) as exc:
                    answer = (
                        "حصلت مشكلة أثناء قراءة قاعدة البيانات أو تجهيز محرك البحث.\n\n"
                        f"التفاصيل: `{exc}`"
                    )
                except Exception as exc:
                    answer = f"حصل خطأ غير متوقع: `{exc}`"

            st.markdown(answer)

        st.session_state.messages.append({"role": "assistant", "content": answer})
        st.rerun()


# ----------------------------- Footer / status ----------------------------

st.markdown("---")
st.caption("فطين يعتمد على المعلومات الموجودة في قاعدة بيانات المشروع. إذا لم يجد إجابة، سيطلب توضيح السؤال أو يوضح أن المعلومة غير متاحة.")
