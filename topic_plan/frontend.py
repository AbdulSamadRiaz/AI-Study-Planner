import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
from backend.auth import authenticate_user, register_user
from recommender.app import build_engine

st.set_page_config(
    page_title="GraphLearn — AI Study Planner",
    page_icon="🎓",
    layout="wide",
)

# --- Theme-Adaptive Styling (Works cleanly in Dark, White/Light, and System themes) ---
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    color-scheme: light dark;
}

html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

/* Adaptive Top Navigation Bar */
.gl-navbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background-color: rgba(99, 102, 241, 0.08);
    border: 1px solid rgba(99, 102, 241, 0.28);
    border-radius: 14px;
    padding: 13px 22px;
    margin-bottom: 18px;
    backdrop-filter: blur(8px);
}
.gl-brand {
    font-size: 1.22rem;
    font-weight: 800;
    color: light-dark(#3730A3, #93C5FD) !important;
    letter-spacing: -0.02em;
}
.gl-badge {
    font-size: 0.76rem;
    font-weight: 700;
    background-color: rgba(59, 130, 246, 0.16);
    color: light-dark(#1D4ED8, #93C5FD) !important;
    padding: 4px 11px;
    border-radius: 999px;
    margin-left: 10px;
    border: 1px solid rgba(59, 130, 246, 0.35);
}
.gl-user-pill {
    font-size: 0.85rem;
    font-weight: 600;
    background-color: rgba(148, 163, 184, 0.16);
    color: light-dark(#0F172A, #F1F5F9) !important;
    padding: 6px 14px;
    border-radius: 999px;
    border: 1px solid rgba(148, 163, 184, 0.35);
}

/* Adaptive Hero Banner */
.gl-hero {
    background: linear-gradient(125deg, rgba(79, 70, 229, 0.16) 0%, rgba(124, 58, 237, 0.14) 55%, rgba(14, 165, 233, 0.16) 100%);
    border: 1px solid rgba(99, 102, 241, 0.35);
    border-left: 5px solid #4F46E5;
    border-radius: 16px;
    padding: 22px 26px;
    margin-bottom: 18px;
}
.gl-hero h2, .gl-hero p, .gl-hero strong {
    color: light-dark(#0F172A, #F8FAFC) !important;
}
.gl-hero-kicker {
    display: inline-block;
    font-size: 0.74rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: light-dark(#4338CA, #93C5FD) !important;
    margin-bottom: 6px;
}

/* Forms */
[data-testid="stForm"] {
    background-color: rgba(148, 163, 184, 0.07) !important;
    border: 1px solid rgba(148, 163, 184, 0.28) !important;
    border-radius: 14px !important;
    padding: 22px !important;
}

/* Topic Cards */
.gl-topic-card {
    background-color: rgba(148, 163, 184, 0.07);
    border: 1px solid rgba(148, 163, 184, 0.25);
    border-radius: 12px;
    padding: 13px 16px;
    margin-bottom: 10px;
}
.gl-topic-unlocked {
    border-left: 4px solid #3B82F6;
}
.gl-topic-mastered {
    border-left: 4px solid #10B981;
}
.gl-topic-locked {
    border-left: 4px solid #F59E0B;
}

.gl-pill-mastered {
    background-color: rgba(16, 185, 129, 0.18);
    color: light-dark(#047857, #6EE7B7) !important;
    border: 1px solid rgba(16, 185, 129, 0.45);
    padding: 3px 10px;
    border-radius: 999px;
    font-weight: 700;
    font-size: 0.76rem;
}
.gl-pill-unlocked {
    background-color: rgba(59, 130, 246, 0.18);
    color: light-dark(#1D4ED8, #93C5FD) !important;
    border: 1px solid rgba(59, 130, 246, 0.45);
    padding: 3px 10px;
    border-radius: 999px;
    font-weight: 700;
    font-size: 0.76rem;
}
.gl-pill-locked {
    background-color: rgba(245, 158, 11, 0.18);
    color: light-dark(#B45309, #FCD34D) !important;
    border: 1px solid rgba(245, 158, 11, 0.45);
    padding: 3px 10px;
    border-radius: 999px;
    font-weight: 700;
    font-size: 0.76rem;
}

/* MCQ Radio Options: identical before selection, BLACK indicator & border once selected */
div[role="radiogroup"] {
    gap: 8px;
}
div[role="radiogroup"] > label {
    background-color: rgba(148, 163, 184, 0.06) !important;
    border: 1px solid rgba(148, 163, 184, 0.30) !important;
    border-radius: 10px !important;
    padding: 10px 14px !important;
    cursor: pointer;
}
div[role="radiogroup"] > label:hover {
    border-color: #4F46E5 !important;
}
div[role="radiogroup"] > label > div:first-child {
    background-color: #FFFFFF !important;
    border: 2px solid #64748B !important;
}
div[role="radiogroup"] > label[data-checked="true"] > div:first-child,
div[role="radiogroup"] > label:has(input:checked) > div:first-child {
    background-color: #000000 !important;
    border: 2px solid #000000 !important;
}
div[role="radiogroup"] > label[data-checked="true"],
div[role="radiogroup"] > label:has(input:checked) {
    border: 2px solid #000000 !important;
    background-color: rgba(99, 102, 241, 0.14) !important;
}

/* Primary Buttons */
div.stButton > button,
div.stFormSubmitButton > button {
    background: linear-gradient(135deg, #4F46E5 0%, #2563EB 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.56rem 1.3rem !important;
    font-weight: 600 !important;
}
div.stButton > button p,
div.stFormSubmitButton > button p {
    color: #FFFFFF !important;
}

/* KPI & Recommendation Cards */
.gl-kpi {
    background-color: rgba(148, 163, 184, 0.08);
    border: 1px solid rgba(148, 163, 184, 0.26);
    border-radius: 14px;
    padding: 16px 18px;
    text-align: center;
}
.gl-kpi-val {
    font-size: 1.65rem;
    font-weight: 800;
}
.gl-kpi-lbl {
    font-size: 0.82rem;
    font-weight: 600;
    color: light-dark(#475569, #94A3B8) !important;
    margin-top: 4px;
}
.gl-rec-card {
    background-color: rgba(16, 185, 129, 0.08);
    border: 1px solid rgba(16, 185, 129, 0.30);
    border-left: 4px solid #10B981;
    border-radius: 12px;
    padding: 13px 15px;
    margin-bottom: 10px;
}

/* Final Paper Banners & Celebration */
.gl-exam-locked {
    background-color: rgba(245, 158, 11, 0.08);
    border: 1px dashed rgba(245, 158, 11, 0.55);
    border-radius: 14px;
    padding: 18px 22px;
    margin: 14px 0;
}
.gl-exam-ready {
    background-color: rgba(16, 185, 129, 0.10);
    border: 1.5px solid rgba(16, 185, 129, 0.55);
    border-radius: 14px;
    padding: 20px 24px;
    margin: 14px 0;
}
.gl-celebration {
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.16) 0%, rgba(59, 130, 246, 0.16) 100%);
    border: 2px solid #10B981;
    border-radius: 18px;
    padding: 26px;
    margin: 16px 0;
    text-align: center;
}

/* Answer Key Cards */
.gl-review-card {
    background-color: rgba(148, 163, 184, 0.07);
    border: 1px solid rgba(148, 163, 184, 0.25);
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 10px;
}
.gl-opt-correct {
    background-color: rgba(16, 185, 129, 0.18);
    border: 1px solid #10B981;
    color: light-dark(#065F46, #6EE7B7) !important;
    border-radius: 8px;
    padding: 8px 12px;
    margin-top: 6px;
    font-weight: 600;
}
.gl-opt-wrong {
    background-color: rgba(239, 68, 68, 0.18);
    border: 1px solid #EF4444;
    color: light-dark(#991B1B, #FCA5A5) !important;
    border-radius: 8px;
    padding: 8px 12px;
    margin-top: 6px;
    font-weight: 600;
}
.gl-opt-neutral {
    background-color: rgba(148, 163, 184, 0.08);
    border: 1px solid rgba(148, 163, 184, 0.22);
    color: light-dark(#334155, #CBD5E1) !important;
    border-radius: 8px;
    padding: 8px 12px;
    margin-top: 6px;
}
.gl-sub {
    color: light-dark(#475569, #94A3B8) !important;
}
.gl-strong {
    color: light-dark(#0F172A, #F8FAFC) !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# --- Safe Session State Initialization ---
_DEFAULTS = {
    "auth_page": "register",
    "current_user": None,
    "engine": None,
    "flash_message": None,
    "last_quiz_review": None,
    "final_paper_questions": None,
    "final_exam_result": None,
    "trigger_celebration": False,
}
for _k, _v in _DEFAULTS.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v

if st.session_state.get("engine") is None:
    st.session_state["engine"] = build_engine()


def render_navbar(user_name: str | None = None) -> None:
    right_badge = (
        f'<span class="gl-user-pill">👤 {user_name}</span>'
        if user_name
        else '<span class="gl-user-pill">✨ Adaptive Graph Learning</span>'
    )
    st.markdown(
        f'<div class="gl-navbar"><div><span class="gl-brand">🎓 GraphLearn</span><span class="gl-badge">AI Study Planner</span></div><div>{right_badge}</div></div>',
        unsafe_allow_html=True,
    )


def render_curriculum_cards(statuses: list[dict]) -> None:
    for row in statuses:
        status_text = row["status"]
        if status_text == "Mastered":
            card_cls = "gl-topic-card gl-topic-mastered"
            badge = '<span class="gl-pill-mastered">★ Mastered</span>'
        elif status_text == "Locked":
            card_cls = "gl-topic-card gl-topic-locked"
            badge = '<span class="gl-pill-locked">🔒 Locked</span>'
        else:
            card_cls = "gl-topic-card gl-topic-unlocked"
            badge = f'<span class="gl-pill-unlocked">⚡ {status_text}</span>'

        waiting = ", ".join(row["waiting_on"]) if row["waiting_on"] else "None (Ready)"
        st.markdown(
            f'<div class="{card_cls}">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">'
            f'<div><strong style="color:#6366F1 !important;">#{row["topo_order"]} • {row["id"]}</strong> — <strong class="gl-strong">{row["name"]}</strong></div>'
            f'<div>{badge}</div>'
            f'</div>'
            f'<div class="gl-sub" style="margin-top:8px; font-size:0.85rem;">'
            f'Quiz Score: <strong class="gl-strong">{row["last_score"]}</strong> &nbsp;|&nbsp; '
            f'Mastery: <strong class="gl-strong">{row["mastery"]:.2f}</strong> &nbsp;|&nbsp; '
            f'Prerequisites: <strong class="gl-strong">{waiting}</strong>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )


# --- Page 1: Registration ---
def render_register_page() -> None:
    render_navbar()
    _, center, _ = st.columns([1, 1.25, 1])
    with center:
        st.markdown("### Create Your Student Account")
        st.caption("Register once to track Data Structures mastery, unlock topics at ≥ 60%, and qualify for the Final Paper.")
        st.subheader("Student Registration")

        with st.form("register_form"):
            name = st.text_input("Full Name", placeholder="e.g., Abdul Samad")
            email = st.text_input("Email Address", placeholder="e.g., student@university.edu")
            password = st.text_input("Password", type="password", placeholder="Create a password")
            submitted = st.form_submit_button("Register & Continue to Login", use_container_width=True)

            if submitted:
                ok, msg = register_user(name, email, password)
                if ok:
                    st.session_state["flash_message"] = msg
                    st.session_state["auth_page"] = "login"
                    st.rerun()
                else:
                    st.error(msg)

        st.write("")
        if st.button("Already registered? Go to Login"):
            st.session_state["auth_page"] = "login"
            st.rerun()


# --- Page 2: Login ---
def render_login_page() -> None:
    render_navbar()
    _, center, _ = st.columns([1, 1.25, 1])
    with center:
        st.markdown("### Welcome Back")
        st.caption("Sign in with your registered credentials to open your adaptive learning dashboard.")

        flash = st.session_state.get("flash_message")
        if flash:
            st.success(flash)
            st.session_state["flash_message"] = None

        st.subheader("Student Login")

        with st.form("login_form"):
            email = st.text_input("Email Address", placeholder="Enter your registered email")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            submitted = st.form_submit_button("Login to Dashboard", use_container_width=True)

            if submitted:
                ok, result = authenticate_user(email, password)
                if ok:
                    st.session_state["current_user"] = result
                    st.session_state["auth_page"] = "dashboard"
                    st.rerun()
                else:
                    st.error(result)

        st.write("")
        if st.button("Need an account? Back to Register"):
            st.session_state["auth_page"] = "register"
            st.rerun()


# --- Page 3: Main Dashboard ---
def render_dashboard() -> None:
    user = st.session_state.get("current_user")
    if not user:
        st.session_state["auth_page"] = "login"
        st.rerun()
        return

    engine = st.session_state["engine"]
    render_navbar(user_name=user["name"])

    if st.session_state.get("trigger_celebration"):
        st.balloons()
        st.session_state["trigger_celebration"] = False

    # Hero Welcome Banner + Logout
    top_left, top_right = st.columns([5.2, 1])
    with top_left:
        st.markdown(
            f'<div class="gl-hero">'
            f'<span class="gl-hero-kicker">Data Structures Adaptive Path</span>'
            f'<h2 style="margin:0;">Welcome, {user["name"]}! 👋</h2>'
            f'<p style="margin:8px 0 0 0; font-size:0.95rem;">'
            f'Score <strong>≥ 60% (3/5)</strong> per topic to unlock next topics &nbsp;•&nbsp; '
            f'Reach <strong>80% overall across all 5 topics</strong> to schedule the <strong>10-MCQ Final Paper</strong> (pass above <strong>65%</strong>).'
            f'</p>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with top_right:
        st.write("")
        st.write("")
        if st.button("Logout", use_container_width=True):
            st.session_state["current_user"] = None
            st.session_state["last_quiz_review"] = None
            st.session_state["final_paper_questions"] = None
            st.session_state["final_exam_result"] = None
            st.session_state["auth_page"] = "login"
            st.rerun()

    # KPI Summary Row
    statuses = engine.get_topic_statuses()
    total_topics = len(statuses)
    mastered_count = sum(1 for s in statuses if s["status"] == "Mastered")
    unlocked_count = sum(1 for s in statuses if s["status"] != "Locked")
    overall_avg = engine.overall_topic_average()

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(
        f'<div class="gl-kpi"><div class="gl-kpi-val" style="color:#4F46E5 !important;">{total_topics}</div><div class="gl-kpi-lbl">Core DS Topics</div></div>',
        unsafe_allow_html=True,
    )
    k2.markdown(
        f'<div class="gl-kpi"><div class="gl-kpi-val" style="color:#10B981 !important;">{unlocked_count}/{total_topics}</div><div class="gl-kpi-lbl">Unlocked Topics</div></div>',
        unsafe_allow_html=True,
    )
    k3.markdown(
        f'<div class="gl-kpi"><div class="gl-kpi-val" style="color:#0EA5E9 !important;">{mastered_count}/{total_topics}</div><div class="gl-kpi-lbl">Mastered Topics</div></div>',
        unsafe_allow_html=True,
    )
    k4.markdown(
        f'<div class="gl-kpi"><div class="gl-kpi-val" style="color:#8B5CF6 !important;">{int(overall_avg * 100)}%</div><div class="gl-kpi-lbl">Overall Score (Goal: 80%)</div></div>',
        unsafe_allow_html=True,
    )

    st.write("")
    st.progress(
        min(1.0, overall_avg / 0.80),
        text=f"Progress toward Final Paper Eligibility (Overall Average: {int(overall_avg * 100)}% / 80% required across all 5 topics)",
    )
    st.write("")

    # Main 2-Column Overview
    col_left, col_right = st.columns([2.2, 1.1])

    with col_left:
        st.subheader("📚 Data Structures Learning Path")
        render_curriculum_cards(statuses)

    with col_right:
        st.subheader("🎯 Recommended Next to Study")
        recs = engine.recommend_next_topics(top_k=3)
        if recs:
            for idx, rec in enumerate(recs, start=1):
                score_str = f"{int(rec['last_score'] * 100)}%" if rec["last_score"] is not None else "Not attempted"
                unlocks_str = ", ".join(rec["unlocks"]) if rec["unlocks"] else "Final Topic"
                st.markdown(
                    f'<div class="gl-rec-card">'
                    f'<div class="gl-strong" style="font-weight:700;">#{idx} {rec["name"]} ({rec["topic_id"]})</div>'
                    f'<div class="gl-sub" style="font-size:0.85rem; margin-top:4px;">'
                    f'Last Score: <strong class="gl-strong">{score_str}</strong> &nbsp;|&nbsp; '
                    f'AI Mastery: <strong class="gl-strong">{rec["mastery"]:.2f}</strong><br/>'
                    f'Unlocks: {unlocks_str}'
                    f'</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.success("🎉 All topics have reached mastery!")

    st.divider()

    # Interactive 5-Question Topic Quiz Section
    st.subheader("📝 Topic Assessment Quiz (5 Questions)")

    unlocked_ids = [
        tid
        for tid in engine.topics
        if all(engine.is_eligible_for_next(p) for p in engine.prereqs[tid])
    ]

    q_col1, q_col2 = st.columns([2, 1])
    with q_col1:
        selected_id = st.selectbox(
            "Choose an Unlocked Topic to Attempt",
            options=unlocked_ids,
            format_func=lambda tid: f"{tid} — {engine.topics[tid].name}",
        )
    with q_col2:
        days_ago = st.number_input("Days Since Last Review", min_value=0, max_value=90, value=0)

    topic = engine.topics[selected_id]

    with st.form(f"quiz_form_{selected_id}"):
        user_answers = []
        for idx, item in enumerate(topic.questions, start=1):
            st.markdown(f"**Q{idx}. {item.q}**")
            choice = st.radio(
                label=f"Select answer for Q{idx}",
                options=item.options,
                index=None,
                key=f"{selected_id}_q{idx}",
                label_visibility="collapsed",
            )
            user_answers.append(choice)
            st.write("")

        submit_quiz = st.form_submit_button("Submit Quiz & Evaluate Eligibility")

        if submit_quiz:
            if any(ans is None for ans in user_answers):
                st.warning("Please select an answer for all 5 questions before submitting.")
            else:
                correct = sum(
                    1 for chosen, item in zip(user_answers, topic.questions) if chosen == item.answer
                )
                total = len(topic.questions)
                score = correct / total if total else 0.0
                engine.record_quiz(selected_id, score=score, days_since_review=int(days_ago))

                review_items = []
                for idx, (chosen, item) in enumerate(zip(user_answers, topic.questions), start=1):
                    review_items.append(
                        {
                            "num": idx,
                            "question": item.q,
                            "options": item.options,
                            "chosen": chosen,
                            "answer": item.answer,
                            "is_correct": chosen == item.answer,
                        }
                    )

                st.session_state["last_quiz_review"] = {
                    "topic_id": selected_id,
                    "topic_name": topic.name,
                    "correct": correct,
                    "total": total,
                    "score": score,
                    "passed": score >= engine.pass_threshold,
                    "items": review_items,
                }
                st.rerun()

    # Post-Submit Topic Quiz Breakdown
    review = st.session_state.get("last_quiz_review")
    if review:
        st.write("")
        pct = int(review["score"] * 100)
        if review["passed"]:
            st.success(
                f"Passed ({review['correct']}/{review['total']} — {pct}%): Great job, {user['name']}! You scored ≥ 60% on {review['topic_name']}."
            )
        else:
            st.error(
                f"Below 60% ({review['correct']}/{review['total']} — {pct}%): Score at least 3/5 (60%) on {review['topic_name']} to unlock next topics."
            )

        st.subheader(f"📋 Answer Key & Review — {review['topic_name']}")
        for item in review["items"]:
            badge = (
                '<span style="color:#10B981 !important; font-weight:700;">🟢 Correct</span>'
                if item["is_correct"]
                else '<span style="color:#EF4444 !important; font-weight:700;">🔴 Incorrect</span>'
            )
            options_html = ""
            for opt in item["options"]:
                if opt == item["answer"]:
                    options_html += f'<div class="gl-opt-correct">🟢 {opt} &nbsp;<em>(Correct Answer)</em></div>'
                elif opt == item["chosen"] and not item["is_correct"]:
                    options_html += f'<div class="gl-opt-wrong">🔴 {opt} &nbsp;<em>(Your Answer)</em></div>'
                else:
                    options_html += f'<div class="gl-opt-neutral">⚪ {opt}</div>'

            st.markdown(
                f'<div class="gl-review-card">'
                f'<div class="gl-strong" style="font-weight:700;">Q{item["num"]}. {item["question"]} &nbsp;—&nbsp; {badge}</div>'
                f'{options_html}'
                f'</div>',
                unsafe_allow_html=True,
            )

    # Final Paper Section (Scheduled at >= 80% Overall Across All 5 Topics)
    st.divider()
    st.subheader("🏆 Comprehensive Final Paper (10 MCQs Across All 5 Topics)")

    if not engine.is_final_paper_scheduled():
        st.markdown(
            f'<div class="gl-exam-locked">'
            f'<h4 style="margin:0; color:#F59E0B !important;">🔒 Final Paper Not Yet Scheduled</h4>'
            f'<p class="gl-sub" style="margin:6px 0 0 0;">'
            f'Complete quizzes across all 5 Data Structures topics and reach an <strong class="gl-strong">80% overall average</strong> '
            f'(currently <strong class="gl-strong">{int(overall_avg * 100)}%</strong>) to schedule your <strong>10-MCQ Final Paper</strong>.'
            f'</p>'
            f'</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="gl-exam-ready">'
            f'<h4 style="margin:0; color:#10B981 !important;">🎓 Final Paper Scheduled & Ready!</h4>'
            f'<p class="gl-strong" style="margin:6px 0 0 0;">'
            f'Congratulations, <strong>{user["name"]}</strong>! You achieved an overall score of '
            f'<strong>{int(overall_avg * 100)}%</strong> across all 5 topics. '
            f'Answer all <strong>10 MCQs</strong> below and score <strong>above 65%</strong> (7/10 or higher) to pass and celebrate!'
            f'</p>'
            f'</div>',
            unsafe_allow_html=True,
        )

        if st.session_state.get("final_paper_questions") is None:
            st.session_state["final_paper_questions"] = engine.build_final_paper_questions(
                questions_per_topic=2
            )

        final_qs = st.session_state["final_paper_questions"]

        with st.form("final_paper_form"):
            final_answers = []
            for idx, item in enumerate(final_qs, start=1):
                st.markdown(
                    f"**Final Q{idx} [{item['topic_id']} — {item['topic_name']}]:** {item['q']}"
                )
                ans = st.radio(
                    label=f"Select answer for Final Q{idx}",
                    options=item["options"],
                    index=None,
                    key=f"final_q_{idx}",
                    label_visibility="collapsed",
                )
                final_answers.append(ans)
                st.write("")

            submit_final = st.form_submit_button("Submit 10-MCQ Final Paper")

            if submit_final:
                if any(a is None for a in final_answers):
                    st.warning("Please answer all 10 final paper questions before submitting.")
                else:
                    correct_final = sum(
                        1 for chosen, item in zip(final_answers, final_qs) if chosen == item["answer"]
                    )
                    total_final = len(final_qs)
                    final_score = correct_final / total_final if total_final else 0.0
                    passed_final = final_score > engine.final_exam_pass_score

                    st.session_state["final_exam_result"] = {
                        "correct": correct_final,
                        "total": total_final,
                        "score": final_score,
                        "passed": passed_final,
                    }
                    if passed_final:
                        st.session_state["trigger_celebration"] = True
                    st.rerun()

    # Celebration Card if Passed Above 65%
    exam_res = st.session_state.get("final_exam_result")
    if exam_res:
        final_pct = int(exam_res["score"] * 100)
        if exam_res["passed"]:
            st.markdown(
                f'<div class="gl-celebration">'
                f'<div style="font-size:2.4rem;">🎉🏆🎊</div>'
                f'<h2 style="margin:8px 0; color:#10B981 !important;">Congratulations, {user["name"]}! Final Paper Cleared!</h2>'
                f'<p class="gl-strong" style="font-size:1.05rem; margin:8px auto; max-width:680px;">'
                f'You scored <strong>{exam_res["correct"]}/{exam_res["total"]} ({final_pct}%)</strong> — '
                f'passing the <strong>above 65%</strong> requirement across all 5 Data Structures topics!'
                f'</p>'
                f'<div style="margin-top:12px; font-weight:700; color:#3B82F6 !important;">'
                f'🏅 Distinction Unlocked: Data Structures Knowledge Graph Graduate'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        else:
            st.error(
                f"Final Paper Score: {exam_res['correct']}/{exam_res['total']} ({final_pct}%). You need above 65% (at least 7/10) to pass—review your topics and try the Final Paper again!"
            )


# --- Router ---
current_page = st.session_state.get("auth_page", "register")
if current_page == "register":
    render_register_page()
elif current_page == "login":
    render_login_page()
else:
    render_dashboard()