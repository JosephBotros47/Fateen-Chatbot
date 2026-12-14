"""Fateen chatbot engine (importable Python module).

Place isaa.db (from build_database(9).ipynb) in the same directory.
Install scikit-learn before calling the public functions.

Public API:
    find_faq(question, threshold=THRESHOLD) -> (result, message, best_score)
    get_answer(question) -> str
"""
import re
import sqlite3
from contextlib import closing
from functools import lru_cache
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.metrics.pairwise import cosine_similarity

__all__ = ["find_faq", "get_answer"]

DB_PATH = Path(__file__).resolve().with_name("isaa.db")
THRESHOLD = 0.30
MARGIN = 0.10


def _connect():
    """Open the existing database in read-only mode."""
    if not DB_PATH.is_file():
        raise FileNotFoundError(
            "Run build_database(9).ipynb and place isaa.db next to app.py."
        )
    return sqlite3.connect(DB_PATH.resolve().as_uri() + "?mode=ro", uri=True)


# Convert Arabic and Persian digits to English digits.
DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹', '01234567890123456789')
LETTERS = str.maketrans('أإآٱىة', 'اااايه')
CODE_PATTERN = r'(?<![a-z0-9])[a-z]{2,4}\s*[0-9]{3}(?![a-z0-9])'


def normalize_text(text):
    text = text.lower().translate(DIGITS).translate(LETTERS)
    text = re.sub(r'[\u064b-\u065f\u0670ـ]', '', text)  # diacritics and tatweel
    text = re.sub(CODE_PATTERN, lambda m: re.sub(r'\s+', '', m.group()), text)
    return text.strip()


ARABIC_STOP_WORDS = {
    'يا', 'فطين', 'يافطين', 'لو', 'سمحت', 'ممكن', 'عايز', 'عاوز', 'اريد',
    'محتاج', 'بقولك', 'صاحبي', 'معلم', 'كبير', 'هو', 'هي', 'انا',
    'بتاع', 'بتاعت', 'بتاعة', 'اللي', 'ده', 'دي', 'دول', 'بسرعة',
    'من', 'في', 'على', 'عن', 'الى', 'ان', 'إن', 'ارجوك', 'شكرا'
}
ARABIC_STOP_WORDS = {normalize_text(word) for word in ARABIC_STOP_WORDS}

# Keep useful question words, time/order and negation words.
IMPORTANT_ENGLISH = {
    'where', 'who', 'when', 'what', 'which', 'how', 'many', 'much',
    'not', 'no', 'before', 'after', 'without', 'with', 'only', 'first',
    'second', 'third', 'fourth', 'last', 'next', 'one', 'two', 'three',
    'four', 'five', 'more', 'less', 'under', 'over', 'between', 'per'
}
ENGLISH_STOPS = set(ENGLISH_STOP_WORDS) - IMPORTANT_ENGLISH
STOP_WORDS = ARABIC_STOP_WORDS | ENGLISH_STOPS


def remove_stop_words(text):
    return ' '.join(word for word in text.split() if word not in STOP_WORDS)


SYNONYMS = {
    'بريد الكتروني': 'email', 'البريد الالكتروني': 'email',
    'ايميل': 'email', 'الايميل': 'email', 'ميل': 'email', 'الميل': 'email',
    'e mail': 'email',
    'اوضة': 'room', 'الاوضة': 'room', 'غرفة': 'room', 'الغرفة': 'room',
    'روم': 'room', 'قاعة': 'room', 'القاعة': 'room',
    'مقرر': 'course', 'المقرر': 'course', 'كورس': 'course', 'الكورس': 'course',
    'مادة': 'course', 'المادة': 'course', 'لمادة': 'course',
    'اين': 'فين', 'وين': 'فين', 'عاوز': 'عايز', 'اريد': 'عايز',
    'متطلبات سابقة': 'prerequisite', 'المتطلبات السابقة': 'prerequisite',
    'متطلب سابق': 'prerequisite', 'prerequisites': 'prerequisite',
    'ساعات معتمدة': 'credit hours', 'الساعات المعتمدة': 'credit hours',
}
SYNONYMS = {normalize_text(k): normalize_text(v) for k, v in SYNONYMS.items()}


def map_synonyms(text):
    # Longer phrases come first; word boundaries prevent partial replacements.
    for old in sorted(SYNONYMS, key=len, reverse=True):
        text = re.sub(r'\b' + re.escape(old) + r'\b', SYNONYMS[old], text)
    return text


def detect_language(text):
    has_arabic = bool(re.search(r'[\u0621-\u064a]', text))
    has_english = bool(re.search(r'[a-zA-Z]', text))
    if has_arabic and has_english:
        return 'mixed'
    if has_arabic:
        return 'ar'
    return 'en'  # English also serves as the default for numbers/empty input.


def preprocess(text):
    text = normalize_text(text)
    # Extract English words, course/room codes, digits and Arabic words.
    tokens = re.findall(r'[a-z0-9]+|[\u0621-\u064a]+', text)
    text = ' '.join(tokens)
    text = map_synonyms(text)
    return remove_stop_words(text)


def load_questions(conn):
    rows = conn.execute("""
        SELECT COALESCE(intent_faq_id, faq_id), canonical_question FROM faqs
        UNION ALL
        SELECT COALESCE(f.intent_faq_id, f.faq_id), v.variant_text
        FROM question_variants v JOIN faqs f ON f.faq_id = v.faq_id
    """).fetchall()
    faq_ids = []
    texts = []
    for faq_id, text in rows:
        faq_ids.append(faq_id)
        texts.append(text)
    return faq_ids, texts


def build_index(conn):
    faq_ids, texts = load_questions(conn)
    clean_texts = [preprocess(text) for text in texts]
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        token_pattern=r'(?u)\b\w+\b',  # keep single-digit years/levels
        lowercase=False                # already handled in normalize_text
    )
    matrix = vectorizer.fit_transform(clean_texts)
    return vectorizer, matrix, faq_ids


@lru_cache(maxsize=1)
def _load_engine():
    """Build the TF-IDF index and course/room metadata on first use."""
    with closing(_connect()) as conn:
        vectorizer, matrix, faq_ids = build_index(conn)
        course_rows = conn.execute(
            "SELECT course_id, code FROM courses"
        ).fetchall()
        course_codes = {
            normalize_text(code): course_id for course_id, code in course_rows
        }
        room_rows = conn.execute(
            "SELECT DISTINCT room FROM locations WHERE room IS NOT NULL"
        ).fetchall()
        room_prefixes = {
            re.match(r"[a-z]+", normalize_text(row[0])).group()
            for row in room_rows
            if re.match(r"[a-z]+", normalize_text(row[0]))
        }
    return vectorizer, matrix, faq_ids, course_codes, room_prefixes


def score_faqs(question, allowed=None):
    vectorizer, matrix, faq_ids, _, _ = _load_engine()
    question_vector = vectorizer.transform([preprocess(question)])
    scores = cosine_similarity(question_vector, matrix)[0]
    best = {}
    for i in range(len(faq_ids)):
        faq_id = faq_ids[i]
        if allowed is not None and faq_id not in allowed:
            continue
        if faq_id not in best or scores[i] > best[faq_id]:
            best[faq_id] = scores[i]
    return best


def top_two(best):
    first_id, first_score = None, 0.0
    second_score = 0.0
    for faq_id in best:
        score = best[faq_id]
        if score > first_score:
            second_score = first_score
            first_id, first_score = faq_id, score
        elif score > second_score:
            second_score = score
    return first_id, first_score, second_score


def find_course_codes(text):
    _, _, _, course_codes, room_prefixes = _load_engine()
    found = re.findall(CODE_PATTERN, normalize_text(text))
    codes = []
    for code in found:
        prefix = re.match(r"[a-z]+", code).group()
        # Do not reject room codes as unknown courses.
        if code not in course_codes and prefix in room_prefixes:
            continue
        if code not in codes:
            codes.append(code)
    return codes


def allowed_faqs(course_id):
    with closing(_connect()) as conn:
        rows = conn.execute("""
            SELECT COALESCE(intent_faq_id, faq_id)
            FROM faqs WHERE course_id = ?
        """, (course_id,)).fetchall()
    return {row[0] for row in rows}


FALLBACK_EN = 'Sorry, I can only answer questions about courses, locations, contacts and procedures.'
FALLBACK_AR = 'معلش، اقدر اجاوبك عن المواد والأماكن وبيانات التواصل وإجراءات الكلية بس.'
CLARIFY_EN = 'Your question matches more than one topic. Please be more specific.'
CLARIFY_AR = 'سؤالك ممكن يقصد أكتر من حاجة. ممكن توضح قصدك؟'


def find_faq(question, threshold=THRESHOLD):
    """Return (FAQ ID or decision, optional message, best cosine score).

    A score of 0.0 is used when validation ends before similarity scoring.
    The score is cosine similarity, not a probability.
    """
    arabic = detect_language(question) in ("ar", "mixed")
    clarify = CLARIFY_AR if arabic else CLARIFY_EN
    fallback = FALLBACK_AR if arabic else FALLBACK_EN

    if not question.strip():
        return "clarify", "Please type a question. | اكتب سؤالك من فضلك.", 0.0

    allowed = None
    codes = find_course_codes(question)
    _, _, _, course_codes, _ = _load_engine()

    if len(codes) > 1:
        msg = ("حدد كود مادة واحدة في السؤال." if arabic
               else "Please ask about one course code at a time.")
        return "clarify", msg, 0.0

    if codes:
        course_code = codes[0]
        if course_code not in course_codes:
            msg = (
                f"كود المادة {course_code.upper()} مش موجود، راجع الكود." if arabic
                else f"I do not have information about {course_code.upper()}. Please check the code."
            )
            return "clarify", msg, 0.0

        if preprocess(question) == course_code:
            msg = ("عايز تعرف ايه عن المادة دي؟" if arabic
                   else "What would you like to know about this course?")
            return "clarify", msg, 0.0

        allowed = allowed_faqs(course_codes[course_code])

    best = score_faqs(question, allowed)
    first_id, first_score, second_score = top_two(best)
    best_score = float(first_score)

    if first_id is None or first_score < threshold:
        return "fallback", fallback, best_score

    if first_score - second_score < MARGIN:
        return "clarify", clarify, best_score

    return first_id, None, best_score


def get_answer(question):
    """Return only the student-facing answer or clarification/fallback."""
    result, message, score = find_faq(question)

    if message is not None:
        return message

    with closing(_connect()) as conn:
        row = conn.execute(
            "SELECT answer_text FROM faqs WHERE faq_id = ?", (result,)
        ).fetchone()

    answer = row[0]
    parts = answer.split(" | ", 1)

    if len(parts) == 2:
        return parts[1] if detect_language(question) in ("ar", "mixed") else parts[0]

    return answer
