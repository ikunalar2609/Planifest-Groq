import streamlit as st
from app import generate_plan


st.set_page_config(
    page_title="Planifest",
    layout="centered",
    initial_sidebar_state="collapsed",
)


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

* { box-sizing: border-box; margin: 0; padding: 0; }

/* ── Force white background + black text everywhere ── */
html, body,
[class*="css"],
.stApp,
.stApp > div,
section[data-testid="stSidebar"],
div[data-testid="stAppViewContainer"],
div[data-testid="stHeader"],
div[data-testid="stToolbar"],
div[data-testid="stDecoration"],
div[data-testid="stBottom"],
.main, .main > div {
    font-family: 'Inter', sans-serif !important;
    background-color: #ffffff !important;
    color: #111111 !important;
}

/* Hide Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }

.block-container {
    max-width: 680px !important;
    padding: 56px 24px 80px !important;
    margin: 0 auto !important;
    background-color: #ffffff !important;
}

/* ── App Header ── */
.app-header { margin-bottom: 40px; }
.app-title {
    font-size: 26px; font-weight: 700;
    color: #111111; margin-bottom: 4px;
    letter-spacing: -0.3px;
}
.app-sub { font-size: 14px; color: #555555; font-weight: 400; }

/* ── All Labels ── */
.stTextInput > label,
.stSelectbox > label,
.stTextArea > label,
label[data-testid="stWidgetLabel"] {
    font-size: 11px !important;
    font-weight: 600 !important;
    letter-spacing: 0.07em !important;
    color: #555555 !important;
    text-transform: uppercase !important;
    margin-bottom: 6px !important;
    font-family: 'Inter', sans-serif !important;
}

/* ── Text Input ── */
.stTextInput input {
    background: #ffffff !important;
    border: 1px solid #d1d5db !important;
    border-radius: 6px !important;
    color: #111111 !important;
    font-size: 14px !important;
    font-family: 'Inter', sans-serif !important;
    padding: 10px 14px !important;
    box-shadow: none !important;
    transition: border-color .15s !important;
}
.stTextInput input:focus {
    border-color: #111111 !important;
    box-shadow: none !important;
    outline: none !important;
}
.stTextInput input::placeholder { color: #aaaaaa !important; }

/* ── Selectbox ── */
[data-baseweb="select"] > div {
    background: #ffffff !important;
    border: 1px solid #d1d5db !important;
    border-radius: 6px !important;
    box-shadow: none !important;
}
[data-baseweb="select"] > div:focus-within {
    border-color: #111111 !important;
}
[data-baseweb="select"] *,
[data-baseweb="select"] span,
[data-baseweb="select"] div,
[data-baseweb="select"] input {
    color: #111111 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
    background: transparent !important;
}

/* Dropdown menu items */
[data-baseweb="popover"] *,
[data-baseweb="menu"] *,
ul[role="listbox"] *,
li[role="option"] {
    background-color: #ffffff !important;
    color: #111111 !important;
    font-family: 'Inter', sans-serif !important;
}
li[role="option"]:hover,
[data-baseweb="menu-item"]:hover {
    background-color: #f3f4f6 !important;
}

/* ── Textarea ── */
.stTextArea textarea {
    background: #ffffff !important;
    border: 1px solid #d1d5db !important;
    border-radius: 6px !important;
    color: #111111 !important;
    font-size: 14px !important;
    font-family: 'Inter', sans-serif !important;
    padding: 10px 14px !important;
    box-shadow: none !important;
    resize: vertical !important;
}
.stTextArea textarea:focus {
    border-color: #111111 !important;
    box-shadow: none !important;
    outline: none !important;
}
.stTextArea textarea::placeholder { color: #aaaaaa !important; }

/* ── Button ── */
.stButton > button {
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
    font-weight: 600 !important;
    background: #111111 !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 6px !important;
    padding: 13px 24px !important;
    width: 100% !important;
    letter-spacing: 0.01em !important;
    cursor: pointer !important;
    transition: background .15s !important;
    margin-top: 8px !important;
}
.stButton > button:hover { background: #333333 !important; }
.stButton > button:focus { outline: none !important; box-shadow: none !important; }

/* ── Warning / Error / Info boxes ── */
div[data-testid="stAlert"] {
    background: #f9fafb !important;
    color: #111111 !important;
    border-radius: 6px !important;
}

/* ── Spinner ── */
div[data-testid="stSpinner"] p,
div[data-testid="stSpinner"] span {
    color: #111111 !important;
}

/* ── Divider ── */
.divider { height: 1px; background: #e5e7eb; margin: 40px 0; }

/* ── Output titles ── */
.out-title {
    font-size: 20px; font-weight: 700;
    color: #111111; margin-bottom: 4px; letter-spacing: -0.2px;
}
.out-sub { font-size: 13px; color: #555555; margin-bottom: 28px; }

/* ── Plan Card ── */
.plan-card {
    border: 1px solid #e5e7eb; border-radius: 10px;
    padding: 24px; margin-bottom: 16px; background: #ffffff;
}
.plan-name { font-size: 16px; font-weight: 700; color: #111111; margin-bottom: 4px; }
.plan-desc { font-size: 13px; color: #555555; margin-bottom: 20px; line-height: 1.6; }

/* ── Metrics ── */
.metric-row { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 4px; }
.metric-box {
    flex: 1; min-width: 110px;
    background: #f9fafb; border: 1px solid #e5e7eb;
    border-radius: 8px; padding: 12px 14px;
}
.metric-label {
    font-size: 10px; font-weight: 600; letter-spacing: 0.08em;
    text-transform: uppercase; color: #888888; margin-bottom: 4px;
}
.metric-val { font-size: 15px; font-weight: 700; color: #111111; }

/* ── Section Header ── */
.sec-header {
    font-size: 10px; font-weight: 600; letter-spacing: 0.1em;
    text-transform: uppercase; color: #888888;
    margin: 20px 0 10px; padding-bottom: 6px;
    border-bottom: 1px solid #f3f4f6;
}

/* ── Timeline ── */
.tl-item {
    display: flex; gap: 12px; padding: 8px 0;
    border-bottom: 1px solid #f9fafb;
}
.tl-item:last-child { border-bottom: none; }
.tl-dot {
    width: 6px; height: 6px; border-radius: 50%;
    background: #111111; flex-shrink: 0; margin-top: 6px;
}
.tl-phase { font-size: 13px; font-weight: 600; color: #111111; }
.tl-detail { font-size: 12px; color: #555555; line-height: 1.5; margin-top: 1px; }
.tl-dur { font-size: 11px; color: #888888; margin-top: 3px; }

/* ── Tags ── */
.tag-row { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 4px; }
.tag {
    font-size: 11px; font-weight: 500; padding: 3px 10px;
    border-radius: 20px; border: 1px solid #d1d5db;
    background: #f9fafb; color: #111111;
}
</style>
""", unsafe_allow_html=True)


st.markdown("""
<div class="app-header">
    <div class="app-title">Planifest</div>
    <div class="app-sub">Generate a structured project plan from a brief description.</div>
</div>
""", unsafe_allow_html=True)


project_name = st.text_input("Project Name", placeholder="e.g., E-commerce Rebrand")

tech_prefs = [
    "No Preference",
    "Python / Django / FastAPI",
    "React / Next.js / Node.js",
    "Flutter / React Native (Mobile)",
    "AWS / Cloud-Native",
    "Azure / Microsoft Stack",
    "Data & ML (Databricks, Spark)",
    "Java / Spring Boot",
    "Vue.js / Nuxt.js",
    "Ruby on Rails",
]
tech = st.selectbox("Technology Preference", tech_prefs)

col1, col2 = st.columns(2)
with col1:
    month = st.selectbox("Start Month", [
        "January","February","March","April","May","June",
        "July","August","September","October","November","December"
    ], index=2)
with col2:
    year = st.selectbox("Start Year", ["2025","2026","2027","2028"], index=1)

timeline = st.selectbox("Timeline", [
    "1–3 Months", "3–6 Months", "6–12 Months", "Over a Year"
])

project_desc = st.text_area(
    "Description (Optional)",
    placeholder="Describe what you want to build…",
    height=100,
)

generate = st.button("Generate Project Plan")


def render_plans(data: dict):
    plans = data.get("plans", [])
    if not plans:
        st.error("No plans found in the response.")
        return

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="out-title">Your Project Plans</div>
    <div class="out-sub">AI-generated execution strategies tailored to your project.</div>
    """, unsafe_allow_html=True)

    for plan in plans:
        estimates = plan.get("estimates", {})
        tl        = plan.get("timeline", [])
        resources = plan.get("resources", {})

        st.markdown('<div class="plan-card">', unsafe_allow_html=True)

        st.markdown(f"""
        <div class="plan-name">{plan.get('name', 'Plan')}</div>
        <div class="plan-desc">{plan.get('description', '')}</div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="metric-row">
          <div class="metric-box">
            <div class="metric-label">Total Cost</div>
            <div class="metric-val">{estimates.get('total_cost_usd', '—')}</div>
          </div>
          <div class="metric-box">
            <div class="metric-label">Effort</div>
            <div class="metric-val">{estimates.get('effort_hours', '—')}</div>
          </div>
          <div class="metric-box">
            <div class="metric-label">Team Size</div>
            <div class="metric-val">{estimates.get('team_size', '—')}</div>
          </div>
          <div class="metric-box">
            <div class="metric-label">Complexity</div>
            <div class="metric-val">{estimates.get('complexity', '—')}</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="sec-header">Timeline</div>', unsafe_allow_html=True)
        tl_html = ""
        for step in tl:
            tl_html += f"""
            <div class="tl-item">
              <div class="tl-dot"></div>
              <div>
                <div class="tl-phase">{step.get('phase', '')}</div>
                <div class="tl-detail">{step.get('detail', '')}</div>
                <div class="tl-dur">{step.get('duration', '')}</div>
              </div>
            </div>"""
        st.markdown(tl_html, unsafe_allow_html=True)

        def tags(items):
            return "".join(f'<span class="tag">{item}</span>' for item in items)

        st.markdown(f"""
        <div class="sec-header">Roles</div>
        <div class="tag-row">{tags(resources.get('roles', []))}</div>
        <div class="sec-header">Tools</div>
        <div class="tag-row">{tags(resources.get('tools', []))}</div>
        <div class="sec-header">Skills</div>
        <div class="tag-row">{tags(resources.get('skills', []))}</div>
        """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)


if generate:
    if not project_name.strip():
        st.warning("Please enter a project name.")
    else:
        start_date = f"{month} {year}"
        with st.spinner("Generating your project plan…"):
            try:
                result = generate_plan(
                    name=project_name,
                    tech=tech,
                    start=start_date,
                    duration=timeline,
                    desc=project_desc,
                )
                if result:
                    render_plans(result)
                else:
                    st.error("Could not parse the AI response. Please try again.")
            except Exception as e:
                st.error(f"Error: {e}")