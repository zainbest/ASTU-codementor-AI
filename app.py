
import inspect
import streamlit as st

from api_client import ask_learning, generate_exam_api, grade_exam_api


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="ASTU CodeMentor AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# DESIGN SYSTEM
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #f5f8ff;
    color: #14213d;
}

[data-testid="stSidebar"] {
    background: #101d3a;
}

[data-testid="stSidebar"] * {
    color: #edf4ff !important;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #b9c9e5 !important;
}

.hero {
    background: linear-gradient(120deg, #10234b 0%, #1555a5 60%, #08a6c9 100%);
    border-radius: 24px;
    padding: 48px 42px;
    color: white;
    margin-bottom: 28px;
    box-shadow: 0 14px 35px rgba(18, 65, 130, .16);
}

.hero h1 {
    color: white;
    font-size: 42px;
    font-weight: 800;
    line-height: 1.15;
    margin-bottom: 12px;
}

.hero p {
    color: #e0efff;
    font-size: 16px;
    line-height: 1.7;
}

.eyebrow {
    color: #9deaff;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.section-title {
    color: #142c55;
    font-size: 25px;
    font-weight: 800;
    margin-top: 18px;
    margin-bottom: 6px;
}

.muted {
    color: #64748b;
    font-size: 14px;
}

.course-card {
    background: white;
    border: 1px solid #e4ebf5;
    border-radius: 18px;
    padding: 22px;
    min-height: 170px;
    box-shadow: 0 5px 18px rgba(30, 60, 100, .045);
}

.course-icon {
    font-size: 28px;
    margin-bottom: 12px;
}

.course-card h3 {
    color: #142c55;
    font-size: 19px;
    margin: 0 0 8px 0;
}

.course-card p {
    color: #64748b;
    font-size: 13px;
    line-height: 1.6;
}

.info-card {
    background: white;
    border: 1px solid #e4ebf5;
    border-radius: 16px;
    padding: 20px;
    min-height: 125px;
}

.info-card h3 {
    color: #142c55;
    font-size: 17px;
}

.info-card p {
    color: #64748b;
    font-size: 13px;
}

div.stButton > button {
    border-radius: 10px;
    font-weight: 700;
    min-height: 43px;
    border: 0;
}

div.stButton > button[kind="primary"] {
    background: linear-gradient(100deg, #1764c0, #08a6c9);
    color: white;
}

div.stButton > button[kind="secondary"] {
    background: white;
    border: 1px solid #d9e4f2;
    color: #174477;
}

div[data-testid="stForm"] {
    background: white;
    border: 1px solid #e4ebf5;
    border-radius: 16px;
    padding: 22px;
}

[data-testid="stMetric"] {
    background: white;
    padding: 16px;
    border: 1px solid #e4ebf5;
    border-radius: 14px;
}

hr {
    border-color: #e4ebf5;
}

.footer {
    text-align: center;
    color: #8795aa;
    font-size: 12px;
    padding: 25px 0 10px 0;
}

/* ===== INPUT VISIBILITY FIX ===== */

.stApp,
[data-testid="stAppViewContainer"] {
    color: #14213d !important;
}

/* Text area */
[data-testid="stTextArea"] textarea {
    background-color: #ffffff !important;
    color: #14213d !important;
    -webkit-text-fill-color: #14213d !important;
    caret-color: #0878d1 !important;
    border: 1px solid #cbd8e8 !important;
    border-radius: 12px !important;
    font-size: 15px !important;
    opacity: 1 !important;
}

/* Input fields */
[data-testid="stTextInput"] input,
[data-baseweb="input"] input {
    background-color: #ffffff !important;
    color: #14213d !important;
    -webkit-text-fill-color: #14213d !important;
    caret-color: #0878d1 !important;
}

/* Labels and form text */
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] p,
[data-testid="stTextArea"] label,
[data-testid="stSlider"] label {
    color: #263b5b !important;
    opacity: 1 !important;
    font-weight: 600 !important;
}

/* Placeholder */
[data-testid="stTextArea"] textarea::placeholder,
[data-baseweb="input"] input::placeholder {
    color: #8291a8 !important;
    -webkit-text-fill-color: #8291a8 !important;
    opacity: 1 !important;
}

/* Slider text */
[data-testid="stSlider"] {
    color: #263b5b !important;
}

/* Radio and select labels */
[data-testid="stRadio"] label,
[data-testid="stSelectbox"] label {
    color: #263b5b !important;
}

/* ===== ASTU CODEMENTOR — REFINED PRODUCT UI ===== */
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
    --ink: #14233f;
    --muted: #66758f;
    --line: #e6ebf3;
    --brand: #3867e8;
    --brand-dark: #1c3f9b;
    --surface: #ffffff;
    --canvas: #f6f8fc;
}
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif !important;
}
h1, h2, h3, h4, .hero h1, .section-title {
    font-family: 'Space Grotesk', 'DM Sans', sans-serif !important;
    letter-spacing: -0.035em;
}
.stApp {
    background: radial-gradient(ellipse at 85% 0%, rgba(74,119,238,.07), transparent 32%), var(--canvas) !important;
}
[data-testid="stMainBlockContainer"] {
    max-width: 1440px;
    padding-top: 2.1rem;
    padding-bottom: 3rem;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #101d38 0%, #15294c 100%) !important;
    border-right: 1px solid rgba(255,255,255,.06);
}
[data-testid="stSidebar"] > div:first-child { padding-top: 1.4rem; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] strong { color: #fff !important; }
[data-testid="stSidebar"] button {
    border-radius: 11px !important;
    min-height: 44px !important;
    transition: all .18s ease;
}
[data-testid="stSidebar"] button:hover {
    transform: translateX(2px);
    border-color: rgba(130,174,255,.45) !important;
}
.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(118deg, #101f42 0%, #1d438e 55%, #287fd0 100%);
    border: 1px solid rgba(255,255,255,.12);
    border-radius: 25px;
    padding: 54px 48px;
    box-shadow: 0 20px 50px rgba(24,57,119,.16);
}
.hero:after {
    content: "";
    position: absolute;
    width: 310px;
    height: 310px;
    right: -85px;
    top: -145px;
    border: 1px solid rgba(255,255,255,.16);
    border-radius: 50%;
    box-shadow: 0 0 0 35px rgba(255,255,255,.035), 0 0 0 75px rgba(255,255,255,.025);
    pointer-events: none;
}
.hero h1 {
    max-width: 760px;
    font-size: clamp(2.25rem, 4vw, 3.35rem);
    letter-spacing: -.055em;
}
.hero p { max-width: 720px; font-size: 1rem; }
.eyebrow {
    display: inline-flex;
    align-items: center;
    border: 1px solid rgba(157,234,255,.3);
    background: rgba(157,234,255,.09);
    border-radius: 999px;
    padding: 7px 12px;
    letter-spacing: .13em;
    margin-bottom: 15px;
}
.section-title { font-size: 1.65rem; letter-spacing: -.04em; }
.muted { color: var(--muted) !important; line-height: 1.7; }
.course-card, .info-card {
    border: 1px solid var(--line);
    border-radius: 20px;
    background: rgba(255,255,255,.94);
    box-shadow: 0 8px 28px rgba(31,54,91,.045);
    transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease;
}
.course-card:hover, .info-card:hover {
    transform: translateY(-3px);
    border-color: #cbd8f4;
    box-shadow: 0 16px 35px rgba(31,67,130,.09);
}
.course-card { min-height: 220px; padding: 25px; }
.course-icon {
    width: 58px; height: 58px;
    display: flex; align-items: center; justify-content: center;
    border-radius: 16px; background: #f0f4ff;
    border: 1px solid #e4eaff; margin-bottom: 19px;
}
.course-icon img, .course-icon svg {
    display: block; width: 36px; height: 36px; object-fit: contain;
}
.course-card h3, .info-card h3 {
    font-family: 'Space Grotesk', sans-serif;
    letter-spacing: -.025em;
}
.course-card p, .info-card p { line-height: 1.7; }
div.stButton > button, [data-testid="stFormSubmitButton"] button {
    border-radius: 12px !important;
    min-height: 46px; font-weight: 700 !important;
    transition: transform .15s ease, box-shadow .15s ease, filter .15s ease;
}
div.stButton > button:hover, [data-testid="stFormSubmitButton"] button:hover {
    transform: translateY(-1px);
    box-shadow: 0 7px 18px rgba(39,93,190,.15);
    filter: brightness(1.02);
}
div.stButton > button[kind="primary"], [data-testid="stFormSubmitButton"] button[kind="primary"] {
    background: linear-gradient(105deg, #315fda, #278bd0) !important;
    color: #fff !important;
}
div.stButton > button[kind="secondary"] {
    background: rgba(255,255,255,.08) !important;
    border: 1px solid rgba(194,214,255,.17) !important;
}
div[data-testid="stForm"] {
    border: 1px solid var(--line); border-radius: 20px;
    padding: 25px; box-shadow: 0 8px 28px rgba(31,54,91,.04);
}
[data-testid="stTextArea"] textarea, [data-testid="stTextInput"] input {
    border-radius: 12px !important; border: 1px solid #d8e1ef !important;
    background: #fff !important; padding: 12px 14px !important;
    line-height: 1.6 !important;
}
[data-testid="stTextArea"] textarea:focus, [data-testid="stTextInput"] input:focus {
    border-color: #7094ee !important;
    box-shadow: 0 0 0 3px rgba(56,103,232,.11) !important;
}
[data-testid="stMetric"] {
    border: 1px solid var(--line); border-radius: 17px;
    box-shadow: 0 6px 22px rgba(31,54,91,.04);
}
[data-testid="stAlert"], [data-testid="stExpander"] { border-radius: 14px !important; }
[data-testid="stExpander"] { border: 1px solid var(--line) !important; background: #fff; }
.stMarkdown, [data-testid="stMarkdownContainer"] { line-height: 1.68; }
.footer {
    border-top: 1px solid var(--line); margin-top: 42px;
    padding-top: 22px; color: #8794a9;
}
@media (max-width: 768px) {
    [data-testid="stMainBlockContainer"] { padding: 1rem 1rem 2rem; }
    .hero { padding: 34px 25px; border-radius: 20px; }
    .hero h1 { font-size: 2.25rem; }
    .course-card { min-height: 190px; }
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# SESSION STATE
# =========================================================

if "page" not in st.session_state:
    st.session_state.page = "Home"

if "subject" not in st.session_state:
    st.session_state.subject = "dsa"

if "exam_data" not in st.session_state:
    st.session_state.exam_data = None

if "exam_result" not in st.session_state:
    st.session_state.exam_result = None


# =========================================================
# HELPER FUNCTIONS
# =========================================================

SUBJECTS = {
    "Python": "python",
    "C++": "cpp",
    "Data Structures & Algorithms": "dsa",
}

SUBJECT_INFO = {
    "Python": {
        "icon_html": '<img src="https://cdn.simpleicons.org/python/3776AB" alt="Python logo" />',
        "description": "Learn programming fundamentals, functions, data types, and problem solving.",
        "tag": "PROGRAMMING",
    },
    "C++": {
        "icon_html": '<img src="https://cdn.simpleicons.org/cplusplus/00599C" alt="C++ logo" />',
        "description": "Explore object-oriented programming, pointers, arrays, and memory concepts.",
        "tag": "PROGRAMMING",
    },
    "Data Structures & Algorithms": {
        "icon_html": """<svg viewBox="0 0 64 64" role="img" aria-label="Data structures and algorithms icon">
            <g fill="none" stroke="#7C5CFC" stroke-width="3.5" stroke-linecap="round">
                <path d="M32 13 L15 31 M32 13 L49 31 M15 31 L8 49 M15 31 L25 49 M49 31 L39 49 M49 31 L56 49"/>
            </g>
            <g fill="#EEF0FF" stroke="#7C5CFC" stroke-width="3">
                <circle cx="32" cy="11" r="7"/><circle cx="15" cy="31" r="7"/>
                <circle cx="49" cy="31" r="7"/><circle cx="8" cy="51" r="6"/>
                <circle cx="25" cy="51" r="6"/><circle cx="39" cy="51" r="6"/>
                <circle cx="56" cy="51" r="6"/>
            </g>
        </svg>""",
        "description": "Understand algorithms, searching, sorting, complexity, and data structures.",
        "tag": "COMPUTATIONAL THINKING",
    },
}


def show_sources(sources):
    """Display retrieved course-material references when available."""
    if not sources:
        return

    with st.expander("📚 View course-material sources"):
        for index, source in enumerate(sources, start=1):
            if isinstance(source, dict):
                filename = source.get("file_name") or source.get("source_file") or source.get("file", "Course material")
                page = source.get("page_label") or source.get("page") or source.get("slide")
                text = source.get("text") or source.get("content") or ""
                st.markdown(f"**{index}. {filename}**")
                if page:
                    st.caption(f"Page / slide: {page}")
                if text:
                    st.caption(str(text)[:500])
            else:
                st.write(f"{index}. {source}")


def smart_call(function, values, positional_values=None):
    """
    Call a project function using the parameter names it actually defines.
    This helps accommodate small differences in backend function signatures.
    """
    signature = inspect.signature(function)
    kwargs = {}
    has_kwargs = False

    aliases = {
        "subject": ["subject"],
        "topic": ["topic", "question_topic"],
        "count": ["count", "num_questions", "number_of_questions", "n_questions"],
        "question_type": ["question_type", "question_types", "exam_type", "types"],
        "top_k": ["top_k"],
        "exam": ["exam", "exam_data", "questions"],
        "answers": ["answers", "user_answers", "student_answers", "responses"],
    }

    for parameter_name, parameter in signature.parameters.items():
        if parameter.kind == inspect.Parameter.VAR_KEYWORD:
            has_kwargs = True
            continue

        normalized = parameter_name.lower()

        for semantic_name, possible_names in aliases.items():
            if normalized in possible_names and semantic_name in values:
                kwargs[parameter_name] = values[semantic_name]
                break

    if has_kwargs:
        for key, value in values.items():
            kwargs.setdefault(key, value)

    try:
        return function(**kwargs)
    except TypeError:
        if positional_values is not None:
            return function(*positional_values)
        raise


def get_exam_questions(exam_data):
    """Extract questions from common exam result structures."""
    if isinstance(exam_data, dict):
        exam = exam_data.get("exam", exam_data)
        if isinstance(exam, dict):
            return exam.get("questions", [])
    return []


def get_question_value(question, *keys, default=None):
    if not isinstance(question, dict):
        return default
    for key in keys:
        if question.get(key) is not None:
            return question[key]
    return default


def normalize_options(options):
    if isinstance(options, dict):
        return [(str(key), str(value)) for key, value in options.items()]
    if isinstance(options, list):
        result = []
        for index, option in enumerate(options):
            letter = chr(65 + index)
            if isinstance(option, dict):
                key = option.get("label", option.get("key", letter))
                value = option.get("text", option.get("value", str(option)))
                result.append((str(key), str(value)))
            else:
                result.append((letter, str(option)))
        return result
    return []


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:
    st.markdown("""
    <div style="padding:12px 4px 24px 4px;">
        <div style="font-size:30px;">🎓</div>
        <div style="font-size:21px;font-weight:800;">ASTU CodeMentor</div>
        <div style="font-size:11px;color:#9fb5d8;letter-spacing:1px;">
            AI-POWERED LEARNING PLATFORM
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("**NAVIGATION**")

    pages = ["Home", "Learning Mode", "Examination Mode"]

    for page in pages:
        icon = {
            "Home": "⌂",
            "Learning Mode": "📘",
            "Examination Mode": "📝",
        }[page]

        if st.button(
            f"{icon}  {page}",
            key=f"nav_{page}",
            use_container_width=True,
            type="primary" if st.session_state.page == page else "secondary",
        ):
            st.session_state.page = page
            st.rerun()

    st.markdown("---")
    st.markdown("**SELECT YOUR COURSE**")

    selected_label = st.selectbox(
        "Course",
        list(SUBJECTS.keys()),
        index=list(SUBJECTS.values()).index(st.session_state.subject),
        label_visibility="collapsed",
    )
    st.session_state.subject = SUBJECTS[selected_label]

    st.markdown("---")
    st.caption("Built for ASTU students")
    st.caption("Learning • Practice • Progress")


# =========================================================
# HOME PAGE
# =========================================================

if st.session_state.page == "Home":

    st.markdown("""
    <div class="hero">
        <div class="eyebrow">YOUR SMART ACADEMIC COMPANION</div>
        <h1>Learn smarter.<br>Build stronger skills.</h1>
        <p>
            Your AI-powered learning companion for Python, C++,
            and Data Structures & Algorithms — grounded in your
            course materials.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">Welcome to ASTU CodeMentor AI</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="muted">Understand concepts, practice problems, and prepare for examinations with an AI study companion.</p>',
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown("""
        <div class="info-card">
            <div style="font-size:28px;">📘</div>
            <h3>Learning Mode</h3>
            <p>Ask questions, explore concepts, understand code step by step,
            and learn using your course materials.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Start Learning →", key="home_learning", type="primary", use_container_width=True):
            st.session_state.page = "Learning Mode"
            st.rerun()

    with col2:
        st.markdown("""
        <div class="info-card">
            <div style="font-size:28px;">📝</div>
            <h3>Examination Mode</h3>
            <p>Generate practice examinations, answer questions,
            receive grades, and understand your mistakes.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Practice Examination →", key="home_exam", use_container_width=True):
            st.session_state.page = "Examination Mode"
            st.rerun()

    st.markdown('<div class="section-title">Explore your courses</div>', unsafe_allow_html=True)
    st.markdown('<p class="muted">Choose a subject to start learning.</p>', unsafe_allow_html=True)

    course_columns = st.columns(3, gap="medium")

    for column, (name, details) in zip(course_columns, SUBJECT_INFO.items()):
        with column:
            st.markdown(f"""
            <div class="course-card">
                <div class="course-icon">{details['icon_html']}</div>
                <div style="font-size:10px;font-weight:800;letter-spacing:1.3px;color:#8292ad;margin-bottom:7px;">{details['tag']}</div>
                <h3>{name}</h3>
                <p>{details['description']}</p>
            </div>
            """, unsafe_allow_html=True)

            if st.button(f"Study {name} →", key=f"course_{name}", use_container_width=True):
                st.session_state.subject = SUBJECTS[name]
                st.session_state.page = "Learning Mode"
                st.rerun()

    st.markdown("""
    <div class="footer">
        ASTU CodeMentor AI · Academic Learning Assistant
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# LEARNING MODE
# =========================================================

elif st.session_state.page == "Learning Mode":

    st.markdown('<div class="section-title">📘 Learning Workspace</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="muted">Ask questions and learn step by step using your ASTU course materials.</p>',
        unsafe_allow_html=True,
    )

    subject_label = next(
        name for name, code in SUBJECTS.items()
        if code == st.session_state.subject
    )

    st.info(f"Selected course: **{subject_label}**")

    with st.form("learning_form"):
        question = st.text_area(
            "What would you like to learn?",
            placeholder="Example: Explain binary search step by step with an example and analyze its time complexity.",
            height=130,
        )

        top_k = st.slider(
            "Number of course-material references",
            min_value=3,
            max_value=10,
            value=5,
        )

        submitted = st.form_submit_button(
            "✨ Generate Explanation",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        if not question.strip():
            st.warning("Please enter a question first.")
        else:
            with st.spinner("Searching your course materials and preparing an explanation..."):
                try:
                    response = ask_learning(
                        question=question.strip(),
                        subject=st.session_state.subject,
                        top_k=top_k,
                    )

                    if not response.get("success"):
                        raise RuntimeError(response.get("detail", "Learning request failed."))

                    result = response.get("result", {})

                    if isinstance(result, dict):
                        answer = result.get("answer", result.get("response", str(result)))
                        sources = result.get("sources", [])
                    else:
                        answer = str(result)
                        sources = []

                    st.session_state.learning_answer = answer
                    st.session_state.learning_sources = sources

                except Exception as error:
                    st.error(f"Unable to generate the explanation: {error}")

    if st.session_state.get("learning_answer"):
        st.markdown("---")
        st.markdown("### 🤖 CodeMentor's Explanation")
        st.markdown(st.session_state.learning_answer)

        show_sources(st.session_state.get("learning_sources", []))


# =========================================================
# EXAMINATION MODE
# =========================================================

elif st.session_state.page == "Examination Mode":

    st.markdown('<div class="section-title">📝 Examination Workspace</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="muted">Create a practice examination, submit your answers, and review your performance.</p>',
        unsafe_allow_html=True,
    )

    subject_label = next(
        name for name, code in SUBJECTS.items()
        if code == st.session_state.subject
    )

    st.info(f"Selected course: **{subject_label}**")

    with st.form("exam_generation_form"):
        topic = st.text_input(
            "Examination topic",
            placeholder="Example: Binary Search and Sequential Search",
        )

        col1, col2 = st.columns(2)

        with col1:
            count = st.selectbox(
                "Number of questions",
                [5, 10, 15, 20],
                index=0,
            )

        with col2:
            question_type = st.selectbox(
                "Question type",
                ["mixed", "mcq", "true_false", "short_answer", "code_tracing"],
            )

        generate_button = st.form_submit_button(
            "🚀 Generate Examination",
            type="primary",
            use_container_width=True,
        )

    if generate_button:
        if not topic.strip():
            st.warning("Please enter an examination topic.")
        else:
            with st.spinner("Preparing your examination from course materials..."):
                try:
                    response = generate_exam_api(
                        subject=st.session_state.subject,
                        topic=topic.strip(),
                        count=count,
                        question_type=question_type,
                        top_k=5,
                    )

                    if not response.get("success"):
                        raise RuntimeError(response.get("detail", "Exam generation failed."))

                    generated = response.get("exam")

                    if not generated:
                        raise RuntimeError("The API returned an empty examination.")

                    st.session_state.exam_data = generated
                    st.session_state.exam_result = None
                    st.session_state.exam_answers = {}
                    st.success("Your examination has been generated!")

                except Exception as error:
                    st.error(f"Examination generation failed: {error}")

    exam_data = st.session_state.exam_data

    if exam_data:
        questions = get_exam_questions(exam_data)

        if not questions:
            st.warning("The generated result did not contain a readable question list.")
            st.json(exam_data)
        else:
            exam_object = exam_data.get("exam", exam_data) if isinstance(exam_data, dict) else {}
            exam_title = exam_object.get("title", "Practice Examination") if isinstance(exam_object, dict) else "Practice Examination"

            st.markdown("---")
            st.markdown(f"### {exam_title}")
            st.caption(f"{len(questions)} questions · {subject_label}")

            if st.session_state.exam_result is None:
                with st.form("exam_answer_form"):
                    answers = {}

                    for index, question in enumerate(questions):
                        question_text = get_question_value(
                            question, "question", "text", "prompt",
                            default=f"Question {index + 1}",
                        )

                        question_type_value = str(
                            get_question_value(question, "type", "question_type", default="")
                        ).lower()

                        question_id = str(
                            get_question_value(question, "question_id", "id", default=index)
                        )

                        st.markdown(f"**Question {index + 1}.** {question_text}")

                        options = normalize_options(
                            get_question_value(question, "options", default=None)
                        )

                        if options:
                            selected = st.radio(
                                "Choose your answer",
                                options,
                                format_func=lambda item: f"{item[0]}. {item[1]}",
                                key=f"answer_{question_id}",
                                index=None,
                            )
                            answers[question_id] = selected[0] if selected else ""
                        elif "true_false" in question_type_value or "true/false" in question_type_value:
                            answers[question_id] = st.radio(
                                "Choose your answer",
                                ["True", "False"],
                                key=f"answer_{question_id}",
                                index=None,
                            )
                        else:
                            answers[question_id] = st.text_area(
                                "Your answer",
                                key=f"answer_{question_id}",
                                height=90,
                            )

                        st.markdown("---")

                    submitted_exam = st.form_submit_button(
                        "Submit Examination",
                        type="primary",
                        use_container_width=True,
                    )

                if submitted_exam:
                    try:
                        prepared_answers = {
                            str(get_question_value(q, "question_id", "id", default=i)): answers[
                                str(get_question_value(q, "question_id", "id", default=i))
                            ]
                            for i, q in enumerate(questions)
                        }

                        response = grade_exam_api(
                            exam=exam_data.get("exam", exam_data)
                                if isinstance(exam_data, dict)
                                else exam_data,
                            answers=prepared_answers,
                        )

                        if not response.get("success"):
                            raise RuntimeError(response.get("detail", "Exam grading failed."))

                        grading = response.get("result")

                        if grading is None:
                            raise RuntimeError("The API returned an empty grading result.")

                        st.session_state.exam_result = grading
                        st.rerun()

                    except Exception as error:
                        st.error(f"Unable to grade your examination: {error}")

            else:
                result = st.session_state.exam_result

                st.markdown("### 📊 Your Examination Results")

                if isinstance(result, dict):
                    score = result.get("earned_marks", result.get("score", 0))
                    percentage = result.get("percentage", 0)
                    total = result.get("total_marks", 0)

                    col1, col2, col3 = st.columns(3)
                    col1.metric("Score", score)
                    col2.metric("Total Marks", total)
                    col3.metric("Percentage", f"{percentage}%")

                    if isinstance(percentage, (int, float)):
                        if percentage >= 80:
                            st.success("Excellent work! Keep it up.")
                        elif percentage >= 50:
                            st.info("Good effort. Review the explanations to improve.")
                        else:
                            st.warning("Keep practicing. Review the topics and try again.")

                    details = result.get("results", result.get("details", []))

                    if details:
                        st.markdown("#### Review your answers")

                        for index, item in enumerate(details, start=1):
                            if not isinstance(item, dict):
                                continue

                            is_correct = item.get("correct", False)
                            label = "✅ Correct" if is_correct else "❌ Incorrect"

                            with st.expander(f"Question {index} — {label}"):
                                st.write(item.get("question", ""))
                                st.write("**Your answer:**", item.get("submitted_answer", ""))
                                st.write("**Correct answer:**", item.get("correct_answer", ""))
                                st.write("**Explanation:**", item.get("explanation", ""))
                                st.write(
                                    f"Marks awarded: {item.get('marks_awarded', 0)}"
                                )
                    else:
                        st.json(result)

                else:
                    st.write(result)

                if st.button("🔄 Start a New Examination", type="primary"):
                    st.session_state.exam_data = None
                    st.session_state.exam_result = None
                    st.rerun()

    st.markdown("""
    <div class="footer">
        Practice consistently. Understand deeply. Improve continuously.
    </div>
    """, unsafe_allow_html=True)
