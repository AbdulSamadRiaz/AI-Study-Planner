import streamlit as st
from backend.auth import authenticate_user, register_user
from recommender.app import build_engine

st.set_page_config(
    page_title="GraphLearn — AI Study Planner",
    page_icon="🎓",
    layout="wide",
)

# --- Professional EdTech Website Styling ---
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }
        header[data-testid="stHeader"] {
            background-color: #FFFFFF !important;
            border-bottom: 1px solid #E2E8F0 !important;
        }

        h1, h2, h3, h4, h5, h6, p, span, label, li,
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] span,
        [data-testid="stWidgetLabel"] p,
        [data-testid="stCaptionContainer"] p {
            color: #0F172A !important;
            font-family: 'Plus Jakarta Sans', sans-serif !important;
        }

        /* Top Navigation Bar */
        .top-navbar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 14px 24px;
            margin-bottom: 20px;
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
        }
        .brand-logo {
            font-size: 1.2rem;
            font-weight: 800;
            color: #1D4ED8 !important;
            letter-spacing: -0.02em;
        }
        .brand-tag {
            font-size: 0.78rem;
            font-weight: 600;
            background: #EFF6FF;
            color: #1D4ED8 !important;
            padding: 4px 10px;
            border-radius: 999px;
            margin-left: 10px;
            border: 1px solid #BFDBFE;
        }
        .user-pill {
            font-size: 0.88rem;
            font-weight: 600;
            background: #F1F5F9;
            color: #0F172A !important;
            padding: 6px 14px;
            border-radius: 999px;
            border: 1px solid #CBD5E1;
        }

        /* Hero Welcome Banner */
        .hero-banner {
            background: linear-gradient(120deg, #EFF6FF 0%, #F8FAFC 55%, #ECFDF5 100%);
            border: 1px solid #DBEAFE;
            border-radius: 16px;
            padding: 24px 28px;
            margin-bottom: 22px;
            box-shadow: 0 4px 16px rgba(37, 99, 235, 0.06);
        }

        /* Forms & containers */
        [data-testid="stForm"] {
            background-color: #F8FAFC !important;
            border: 1px solid #E2E8F0 !important;
            border-radius: 14px !important;
            padding: 22px !important;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
        }

        /* Inputs */
        .stTextInput > div > div > input,
        .stNumberInput > div > div > input {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 10px !important;
        }
        .stNumberInput button {
            background-color: #F1F5F9 !important;
            color: #0F172A !important;
            border: 1px solid #CBD5E1 !important;
        }
        [data-baseweb="select"] > div {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 10px !important;
        }
        [data-baseweb="select"] span,
        [data-baseweb="popover"] li,
        [data-baseweb="menu"] {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
        }

        /* Tables */
        [data-testid="stTable"] table {
            background-color: #FFFFFF !important;
            border: 1px solid #E2E8F0 !important;
            border-radius: 12px !important;
            overflow: hidden;
        }
        [data-testid="stTable"] th {
            background-color: #F1F5F9 !important;
            color: #0F172A !important;
            font-weight: 700 !important;
        }
        [data-testid="stTable"] td {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            border-top: 1px solid #E2E8F0 !important;
        }

        /* MCQ Radio Options: identical before selection, BLACK once selected */
        div[role="radiogroup"] {
            gap: 8px;
        }
        div[role="radiogroup"] > label {
            background-color: #FFFFFF !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 10px !important;
            padding: 10px 14px !important;
            cursor: pointer;
            transition: all 0.15s ease;
        }
        div[role="radiogroup"] > label:hover {
            border-color: #2563EB !important;
            background-color: #F8FAFC !important;
        }
        div[role="radiogroup"] > label > div:first-child {
            background-color: #FFFFFF !important;
            border: 2px solid #475569 !important;
        }
        div[role="radiogroup"] > label[data-checked="true"] > div:first-child,
        div[role="radiogroup"] > label:has(input:checked) > div:first-child {
            background-color: #000000 !important;
            border: 2px solid #000000 !important;
        }
        div[role="radiogroup"] > label[data-checked="true"],
        div[role="radiogroup"] > label:has(input:checked) {
            border: 2px solid #000000 !important;
            background-color: #F1F5F9 !important;
        }

        /* Primary buttons */
        div.stButton > button,
        div.stFormSubmitButton > button {
            background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%) !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 10px !important;
            padding: 0.58rem 1.3rem !important;
            font-weight: 600 !important;
            box-shadow: 0 2px 6px rgba(37, 99, 235, 0.25);
        }
        div.stButton > button:hover,
        div.stFormSubmitButton > button:hover {
            background: linear-gradient(135deg, #1D4ED8 0%, #1E40AF 100%) !important;
        }
        div.stButton > button p,
        div.stFormSubmitButton > button p {
            color: #FFFFFF !important;
        }

        /* Metric & Feature Cards */
        .kpi-card {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 18px 20px;
            text-align: center;
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
        }
        .kpi-value {
            font-size: 1.7rem;
            font-weight: 800;
            color: #2563EB !important;
        }
        .kpi-label {
            font-size: 0.85rem;
            font-weight: 500;
            color: #475569 !important;
            margin-top: 4px;
        }
        .rec-card {
            background-color: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-left: 5px solid #10B981;
            border-radius: 12px;
            padding: 14px 16px;
            margin-bottom: 12px;
        }
        .exam-banner-ready {
            background: linear-gradient(135deg, #ECFDF5 0%, #EFF6FF 100%);
            border: 1.5px solid #10B981;
            border-radius: 16px;
            padding: 22px 26px;
            margin: 16px 0;
        }
        .exam-banner-locked {
            background-color: #F8FAFC;
            border: 1px dashed #94A3B8;
            border-radius: 16px;
            padding: 20px 24px;
            margin: 16px 0;
        }
        .celebration-card {
            background: linear-gradient(135deg, #FEF9C3 0%, #ECFDF5 50%, #EFF6FF 100%);
            border: 2px solid #16A34A;
            border-radius: 18px;
            padding: 28px;
            margin: 18px 0;
            text-align: center;
            box-shadow: 0 10px 25px rgba(22, 163, 74, 0.14);
        }
        .review-card {
            background-color: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 14px 18px;
            margin-bottom: 12px;
        }
        .opt-correct {
            background-color: #DCFCE7;
            border: 1.5px solid #16A34A;
            color: #14532D !important;
            border-radius: 8px;
            padding: 8px 12px;
            margin-top: 6px;
            font-weight: 600;
        }
        .opt-wrong {
            background-color: #FEE2E2;
            border: 1.5px solid #DC2626;
            color: #7F1D1D !important;
            border-radius: 8px;
            padding: 8px 12px;
            margin-top: 6px;
            font-weight: 600;
        }
        .opt-neutral {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            color: #334155 !important;
            border-radius: 8px;
            padding: 8px 12px;
            margin-top: 6px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Session State Initialization ---
if "auth_page" not in st.session_state:
    st.session_state.auth_page = "register"
if "current_user" not in st.session_state:
    st.session_state.current_user = None
if "engine" not in st.session_state:
    st.session_state.engine = build_engine()
if "flash_message" not in st.session_state:
    st.session_state.flash_message = None
if "last_quiz_review" not in st.session_state:
    st.session_state.last_quiz_review = None
if "final_paper_questions" not in st.session_state:
    st.session_state.final_paper_questions = None
if "final_exam_result" not in st.session_state:
    st.session_state.final_exam_result = None
if "trigger_celebration" not in st.session_state:
    st.session_state.trigger_celebration = False


def render_navbar(user_name: str | None = None) -> None:
    right_badge = (
        f'<span class="user-pill">👤 {user_name}</span>'
        if user_name
        else '<span class="user-pill">DAG + Priority Queue AI</span>'
    )
    st.markdown(
        f"""
        <div class="top-navbar">
            <div>
                <span class="brand-logo">🎓 GraphLearn</span>
                <span class="brand-tag">AI Study Planner</span>
            </div>
            <div>{right_badge}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --- Page 1: Registration ---
def render_register_page() -> None:
    render_navbar()
    _, center, _ = st.columns([1, 1.25, 1])
    with center:
        st.markdown("### Create Your Student Account")
        st.caption("Register once to track your Data Structures mastery, unlock topics above 60%, and qualify for the Final Paper.")
        st.subheader("Student Registration")

        with st.form("register_form"):
            name = st.text_input("Full Name", placeholder="e.g., Abdul Samad")
            email = st.text_input("Email Address", placeholder="e.g., student@university.edu")
            password = st.text_input("Password", type="password", placeholder="Create a password")
            submitted = st.form_submit_button("Register & Continue to Login", use_container_width=True)

            if submitted:
                ok, msg = register_user(name, email, password)
                if ok:
                    st.session_state.flash_message = msg
                    st.session_state.auth_page = "login"
                    st.rerun()
                else:
                    st.error(msg)

        st.write("")
        if st.button("Already registered? Go to Login"):
            st.session_state.auth_page = "login"
            st.rerun()


# --- Page 2: Login ---
def render_login_page() -> None:
    render_navbar()
    _, center, _ = st.columns([1, 1.25, 1])
    with center:
        st.markdown("### Welcome Back")
        st.caption("Sign in with your registered credentials to open your adaptive learning dashboard.")

        if st.session_state.flash_message:
            st.success(st.session_state.flash_message)
            st.session_state.flash_message = None

        st.subheader("Student Login")

        with st.form("login_form"):
            email = st.text_input("Email Address", placeholder="Enter your registered email")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            submitted = st.form_submit_button("Login to Dashboard", use_container_width=True)

            if submitted:
                ok, result = authenticate_user(email, password)
                if ok:
                    st.session_state.current_user = result
                    st.session_state.auth_page = "dashboard"
                    st.rerun()
                else:
                    st.error(result)

        st.write("")
        if st.button("Need an account? Back to Register"):
            st.session_state.auth_page = "register"
            st.rerun()


# --- Page 3: Main Dashboard ---
def render_dashboard() -> None:
    user = st.session_state.current_user
    engine = st.session_state.engine

    render_navbar(user_name=user["name"])

    # Trigger balloons once after passing Final Paper above 65%
    if st.session_state.trigger_celebration:
        st.balloons()
        st.session_state.trigger_celebration = False

    # Hero Welcome Banner + Logout
    top_left, top_right = st.columns([5.2, 1])
    with top_left:
        st.markdown(
            f"""
            <div class="hero-banner">
                <h2 style="margin:0; color:#1E3A8A !important;">Welcome, {user['name']}! 👋</h2>
                <p style="margin:8px 0 0 0; color:#1E293B !important; font-size:0.96rem;">
                    Course: <strong>Data Structures (5 Topics)</strong> &nbsp;•&nbsp;
                    Score <strong>≥ 60% (3/5)</strong> per topic to unlock next topics &nbsp;•&nbsp;
                    Reach <strong>80% overall across all 5 topics</strong> to schedule the <strong>10-MCQ Final Paper</strong> (pass above <strong>65%</strong>).
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with top_right:
        st.write("")
        st.write("")
        if st.button("Logout", use_container_width=True):
            st.session_state.current_user = None
            st.session_state.last_quiz_review = None
            st.session_state.final_exam_result = None
            st.session_state.auth_page = "login"
            st.rerun()

    # KPI Summary Row
    statuses = engine.get_topic_statuses()
    total_topics = len(statuses)
    mastered_count = sum(1 for s in statuses if s["status"] == "Mastered")
    unlocked_count = sum(1 for s in statuses if s["status"] != "Locked")
    overall_avg = engine.overall_topic_average()

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(
        f'<div class="kpi-card"><div class="kpi-value">{total_topics}</div><div class="kpi-label">Core DS Topics</div></div>',
        unsafe_allow_html=True,
    )
    k2.markdown(
        f'<div class="kpi-card"><div class="kpi-value" style="color:#16A34A !important;">{unlocked_count}/{total_topics}</div><div class="kpi-label">Unlocked Topics</div></div>',
        unsafe_allow_html=True,
    )
    k3.markdown(
        f'<div class="kpi-card"><div class="kpi-value" style="color:#0284C7 !important;">{mastered_count}/{total_topics}</div><div class="kpi-label">Mastered Topics</div></div>',
        unsafe_allow_html=True,
    )
    k4.markdown(
        f'<div class="kpi-card"><div class="kpi-value" style="color:#7C3AED !important;">{int(overall_avg * 100)}%</div><div class="kpi-label">Overall Score (Target: 80%)</div></div>',
        unsafe_allow_html=True,
    )

    st.write("")
    st.progress(min(1.0, overall_avg / 0.80), text=f"Progress toward Final Paper Eligibility (Overall Average: {int(overall_avg * 100)}% / 80% required across all 5 topics)")
    st.write("")

    # Main 2-Column Overview: Topological Curriculum & Priority Queue Recommendations
    col_left, col_right = st.columns([2.15, 1.15])

    with col_left:
        st.subheader("📚 Data Structures Curriculum (Topological Sequence)")
        st.table(statuses)

    with col_right:
        st.subheader("🎯 Recommended Next to Study")
        recs = engine.recommend_next_topics(top_k=3)
        if recs:
            for idx, rec in enumerate(recs, start=1):
                score_str = f"{int(rec['last_score'] * 100)}%" if rec["last_score"] is not None else "Not attempted"
                unlocks_str = ", ".join(rec["unlocks"]) if rec["unlocks"] else "Final Topic"
                st.markdown(
                    f"""
                    <div class="rec-card">
                        <div style="font-weight:700; color:#0F172A !important;">#{idx} {rec['name']} ({rec['topic_id']})</div>
                        <div style="font-size:0.85rem; color:#334155 !important; margin-top:4px;">
                            Last Score: <strong>{score_str}</strong> &nbsp;|&nbsp;
                            AI Mastery: <strong>{rec['mastery']:.2f}</strong><br/>
                            Unlocks: {unlocks_str}
                        </div>
                    </div>
                    """,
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

                st.session_state.last_quiz_review = {
                    "topic_id": selected_id,
                    "topic_name": topic.name,
                    "correct": correct,
                    "total": total,
                    "score": score,
                    "passed": score >= engine.pass_threshold,
                    "items": review_items,
                }
                st.rerun()

    # --- Post-Submit Topic Quiz Breakdown ---
    review = st.session_state.last_quiz_review
    if review:
        st.write("")
        pct = int(review["score"] * 100)
        if review["passed"]:
            st.markdown(
                f"""
                <div style="background-color:#DCFCE7; border:1.5px solid #16A34A; border-radius:12px; padding:14px 18px; margin-bottom:14px; color:#14532D !important;">
                    <strong>✅ Passed ({review['correct']}/{review['total']} — {pct}%):</strong>
                    Great job, {user['name']}! You scored ≥ 60% on <strong>{review['topic_name']}</strong> and unlocked dependent topics.
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"""
                <div style="background-color:#FEE2E2; border:1.5px solid #DC2626; border-radius:12px; padding:14px 18px; margin-bottom:14px; color:#7F1D1D !important;">
                    <strong>❌ Below 60% ({review['correct']}/{review['total']} — {pct}%):</strong>
                    Score at least 3/5 (60%) on <strong>{review['topic_name']}</strong> to unlock next topics. Review the answers below and try again.
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.subheader(f"📋 Answer Key & Review — {review['topic_name']}")
        for item in review["items"]:
            badge = (
                '<span style="color:#16A34A !important; font-weight:700;">🟢 Correct</span>'
                if item["is_correct"]
                else '<span style="color:#DC2626 !important; font-weight:700;">🔴 Incorrect</span>'
            )
            options_html = ""
            for opt in item["options"]:
                if opt == item["answer"]:
                    options_html += f'<div class="opt-correct">🟢 {opt} &nbsp;<em>(Correct Answer)</em></div>'
                elif opt == item["chosen"] and not item["is_correct"]:
                    options_html += f'<div class="opt-wrong">🔴 {opt} &nbsp;<em>(Your Answer)</em></div>'
                else:
                    options_html += f'<div class="opt-neutral">⚪ {opt}</div>'

            st.markdown(
                f"""
                <div class="review-card">
                    <div style="font-weight:700; color:#0F172A !important;">
                        Q{item['num']}. {item['question']} &nbsp;—&nbsp; {badge}
                    </div>
                    {options_html}
                </div>
                """,
                unsafe_allow_html=True,
            )

    # --- Final Paper Section (Scheduled at >= 80% Overall Across All 5 Topics) ---
    st.divider()
    st.subheader("🏆 Comprehensive Final Paper (10 MCQs Across All 5 Topics)")

    if not engine.is_final_paper_scheduled():
        remaining_pct = max(0, int((0.80 - overall_avg) * 100))
        st.markdown(
            f"""
            <div class="exam-banner-locked">
                <h4 style="margin:0; color:#334155 !important;">🔒 Final Paper Not Yet Scheduled</h4>
                <p style="margin:6px 0 0 0; color:#475569 !important;">
                    Complete quizzes across all 5 Data Structures topics and reach an <strong>overall average of 80%</strong>
                    (currently <strong>{int(overall_avg * 100)}%</strong>) to schedule your <strong>10-MCQ Final Paper</strong>.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="exam-banner-ready">
                <h4 style="margin:0; color:#14532D !important;">🎓 Final Paper Scheduled & Ready!</h4>
                <p style="margin:6px 0 0 0; color:#1E293B !important;">
                    Congratulations, <strong>{user['name']}</strong>! You achieved an overall score of
                    <strong>{int(overall_avg * 100)}%</strong> across all 5 topics.
                    Answer all <strong>10 MCQs</strong> below and score <strong>above 65%</strong> (7/10 or higher) to pass and celebrate!
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.session_state.final_paper_questions is None:
            st.session_state.final_paper_questions = engine.build_final_paper_questions(questions_per_topic=2)

        final_qs = st.session_state.final_paper_questions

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

                    st.session_state.final_exam_result = {
                        "correct": correct_final,
                        "total": total_final,
                        "score": final_score,
                        "passed": passed_final,
                    }
                    if passed_final:
                        st.session_state.trigger_celebration = True
                    st.rerun()

    # --- Celebration Card if Passed Above 65% ---
    exam_res = st.session_state.final_exam_result
    if exam_res:
        final_pct = int(exam_res["score"] * 100)
        if exam_res["passed"]:
            st.markdown(
                f"""
                <div class="celebration-card">
                    <div style="font-size:2.4rem;">🎉🏆🎊</div>
                    <h2 style="margin:8px 0; color:#14532D !important;">
                        Congratulations, {user['name']}! Final Paper Cleared!
                    </h2>
                    <p style="font-size:1.05rem; color:#1E293B !important; margin:8px auto; max-width:680px;">
                        You scored <strong>{exam_res['correct']}/{exam_res['total']} ({final_pct}%)</strong> —
                        passing the <strong>above 65%</strong> requirement across all 5 Data Structures topics!
                    </p>
                    <div style="margin-top:12px; font-weight:700; color:#1D4ED8 !important;">
                        🏅 Distinction Unlocked: Data Structures Knowledge Graph Graduate
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.error(
                f"Final Paper Score: {exam_res['correct']}/{exam_res['total']} ({final_pct}%). "
                f"You need above 65% (at least 7/10) to pass—review your topics and try the Final Paper again!"
            )


# --- Router ---
if st.session_state.auth_page == "register":
    render_register_page()
elif st.session_state.auth_page == "login":
    render_login_page()
else:
    render_dashboard()