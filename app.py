import os
import io
import csv
import json
import re
from groq import Groq
from dotenv import load_dotenv
from fpdf import FPDF

# Load environment variables from .env
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")


# ─── Groq API ─────────────────────────────────────────────────────────────────

def call_groq(prompt: str) -> str:
    """Send prompt to Groq and return raw response text."""
    client = Groq(api_key=GROQ_API_KEY)
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a senior project manager and technical architect. "
                    "You always respond with valid raw JSON only — no markdown fences, "
                    "no explanation, no preamble. Just the JSON object."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.65,
        max_tokens=2000,
    )
    return response.choices[0].message.content


def build_prompt(name: str, tech: str, start: str, duration: str, desc: str) -> str:
    """Build the prompt string to send to the model."""
    tech_line = (
        f"Technology Stack: {tech}"
        if tech != "No Preference"
        else "Technology Stack: Best-fit for the project"
    )
    desc_line = f"Project Description: {desc}" if desc.strip() else ""

    return f"""Generate a structured project plan for the following project.

Project Name: {name}
{tech_line}
Start Date: {start}
Timeline: {duration}
{desc_line}

Return ONLY a valid JSON object with this exact structure (no markdown, no extra text):

{{
  "plans": [
    {{
      "name": "Essential Plan",
      "description": "Short 1-sentence description of this plan tier.",
      "estimates": {{
        "total_cost_usd": "e.g. $8,000 – $12,000",
        "effort_hours": "e.g. 280 hrs",
        "team_size": "e.g. 3 people",
        "complexity": "Low"
      }},
      "timeline": [
        {{"phase": "Discovery & Scoping",   "duration": "Week 1-2", "detail": "Requirements gathering, stakeholder interviews, tech selection."}},
        {{"phase": "Design & Architecture", "duration": "Week 3",   "detail": "System design, wireframes, database schema."}},
        {{"phase": "Development Sprint 1",  "duration": "Week 4-6", "detail": "Core feature set implementation."}},
        {{"phase": "Testing & QA",          "duration": "Week 7",   "detail": "Unit tests, integration tests, bug fixes."}},
        {{"phase": "Deployment & Handoff",  "duration": "Week 8",   "detail": "CI/CD setup, production release, documentation."}}
      ],
      "resources": {{
        "roles":  ["Project Manager", "Backend Developer", "Frontend Developer"],
        "tools":  ["Jira", "GitHub", "Figma"],
        "skills": ["REST API design", "SQL", "React"]
      }}
    }},
    {{
      "name": "Professional Plan",
      "description": "Short 1-sentence description of this plan tier.",
      "estimates": {{
        "total_cost_usd": "e.g. $20,000 - $30,000",
        "effort_hours": "e.g. 600 hrs",
        "team_size": "e.g. 5 people",
        "complexity": "Medium"
      }},
      "timeline": [
        {{"phase": "Discovery & Planning",   "duration": "Week 1-2",   "detail": "Deep-dive scoping, risk analysis, sprint planning."}},
        {{"phase": "UX & Architecture",      "duration": "Week 3-4",   "detail": "Full UX flow, scalable backend architecture."}},
        {{"phase": "Sprint 1 - Core",        "duration": "Week 5-8",   "detail": "Primary features, API integrations."}},
        {{"phase": "Sprint 2 - Enhancement", "duration": "Week 9-12",  "detail": "Advanced features, performance tuning."}},
        {{"phase": "QA & Security",          "duration": "Week 13-14", "detail": "Load testing, security audit, compliance check."}},
        {{"phase": "Go-Live",                "duration": "Week 15-16", "detail": "Staged rollout, monitoring setup, team training."}}
      ],
      "resources": {{
        "roles":  ["Product Manager", "Tech Lead", "Backend Dev x2", "Frontend Dev", "QA Engineer"],
        "tools":  ["Confluence", "Jira", "GitHub Actions", "AWS", "Figma"],
        "skills": ["Microservices", "DevOps", "Cloud infrastructure", "UX design"]
      }}
    }},
    {{
      "name": "Enterprise Plan",
      "description": "Short 1-sentence description of this plan tier.",
      "estimates": {{
        "total_cost_usd": "e.g. $60,000 - $100,000",
        "effort_hours": "e.g. 1,800 hrs",
        "team_size": "e.g. 10+ people",
        "complexity": "High"
      }},
      "timeline": [
        {{"phase": "Strategy & Discovery",  "duration": "Month 1",    "detail": "Executive alignment, detailed RFP, vendor selection."}},
        {{"phase": "Architecture & Design", "duration": "Month 2",    "detail": "Enterprise architecture, security model, data governance."}},
        {{"phase": "Development Phase 1",   "duration": "Month 3-5",  "detail": "Foundation and core platform build."}},
        {{"phase": "Development Phase 2",   "duration": "Month 6-8",  "detail": "Advanced modules, integrations, AI features."}},
        {{"phase": "Testing & Compliance",  "duration": "Month 9-10", "detail": "Penetration testing, compliance audits, UAT."}},
        {{"phase": "Pilot Launch",          "duration": "Month 11",   "detail": "Limited release to pilot group, feedback loop."}},
        {{"phase": "Full Rollout",          "duration": "Month 12+",  "detail": "Organization-wide deployment, SLA setup, support."}}
      ],
      "resources": {{
        "roles":  ["CTO Advisor", "Solution Architect", "Backend Devs x4", "Frontend Devs x2", "DevOps Engineer", "Data Engineer", "QA Lead", "PM"],
        "tools":  ["Azure DevOps", "Terraform", "Kubernetes", "Datadog", "Salesforce", "PowerBI"],
        "skills": ["Cloud architecture", "Data pipelines", "Kubernetes", "RBAC", "Compliance frameworks"]
      }}
    }}
  ]
}}

Tailor ALL values (costs, durations, roles, tools, skills) specifically to the project details above.
Return only the JSON object — nothing else."""


def parse_plan(raw: str) -> dict | None:
    """Parse JSON from model response, stripping markdown fences if present."""
    raw = re.sub(r"```(?:json)?", "", raw).strip()
    try:
        return json.loads(raw)
    except Exception:
        pass
    match = re.search(r'\{[\s\S]*\}', raw)
    if match:
        try:
            return json.loads(match.group())
        except Exception:
            pass
    return None


def generate_plan(name: str, tech: str, start: str, duration: str, desc: str) -> dict | None:
    """Main function: build prompt -> call API -> parse -> return dict."""
    prompt = build_prompt(name, tech, start, duration, desc)
    raw    = call_groq(prompt)
    return parse_plan(raw)


# ─── CSV Export ───────────────────────────────────────────────────────────────

def generate_csv(data: dict, project_name: str) -> bytes:
    """
    Convert plans dict into a flat CSV file.
    Returns bytes so Streamlit can use it in st.download_button.
    """
    output = io.StringIO()
    writer = csv.writer(output)

    # ── Header row
    writer.writerow([
        "Project Name", "Plan", "Description",
        "Total Cost", "Effort Hours", "Team Size", "Complexity",
        "Phase", "Duration", "Phase Detail",
        "Roles", "Tools", "Skills",
    ])

    for plan in data.get("plans", []):
        estimates = plan.get("estimates", {})
        resources = plan.get("resources", {})
        timeline  = plan.get("timeline", [])

        roles  = " | ".join(resources.get("roles", []))
        tools  = " | ".join(resources.get("tools", []))
        skills = " | ".join(resources.get("skills", []))

        for step in timeline:
            writer.writerow([
                project_name,
                plan.get("name", ""),
                plan.get("description", ""),
                estimates.get("total_cost_usd", ""),
                estimates.get("effort_hours", ""),
                estimates.get("team_size", ""),
                estimates.get("complexity", ""),
                step.get("phase", ""),
                step.get("duration", ""),
                step.get("detail", ""),
                roles,
                tools,
                skills,
            ])

    return output.getvalue().encode("utf-8")


# ─── PDF Export ───────────────────────────────────────────────────────────────

def _safe(text: str) -> str:
    """Replace characters that latin-1 cannot encode so fpdf doesn't crash."""
    return (
        text
        .replace("\u2013", "-")   # en dash
        .replace("\u2014", "-")   # em dash
        .replace("\u2019", "'")   # right single quote
        .replace("\u2018", "'")   # left single quote
        .replace("\u201c", '"')   # left double quote
        .replace("\u201d", '"')   # right double quote
        .replace("\u2022", "*")   # bullet
        .replace("\u00a0", " ")   # non-breaking space
    )


class PlanPDF(FPDF):
    def __init__(self, project_name: str):
        super().__init__()
        self.project_name = project_name
        self.set_margins(20, 20, 20)
        self.set_auto_page_break(auto=True, margin=20)

    def header(self):
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(100, 100, 100)
        self.cell(0, 8, _safe(f"Planifest  |  {self.project_name}"), align="L")
        self.ln(2)
        # thin rule
        self.set_draw_color(220, 220, 220)
        self.set_line_width(0.3)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 8, f"Page {self.page_no()}", align="C")


def generate_pdf(data: dict, project_name: str) -> bytes:
    """
    Build a clean PDF from the plans dict.
    Returns bytes so Streamlit can use it in st.download_button.
    """
    pdf = PlanPDF(project_name)
    pdf.add_page()

    # ── Cover title
    pdf.set_font("Helvetica", "B", 26)
    pdf.set_text_color(17, 17, 17)
    pdf.cell(0, 12, "Planifest", ln=True)

    pdf.set_font("Helvetica", "", 13)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(0, 8, _safe(f"Project Plan  |  {project_name}"), ln=True)
    pdf.ln(4)

    # thin rule
    pdf.set_draw_color(220, 220, 220)
    pdf.set_line_width(0.4)
    pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
    pdf.ln(8)

    plan_colors = [
        (37, 99, 235),    # blue  – Essential
        (6, 182, 212),    # cyan  – Professional
        (139, 92, 246),   # purple – Enterprise
    ]

    for idx, plan in enumerate(data.get("plans", [])):
        estimates = plan.get("estimates", {})
        timeline  = plan.get("timeline", [])
        resources = plan.get("resources", {})
        color     = plan_colors[idx % len(plan_colors)]

        # ── Plan name bar
        pdf.set_fill_color(*color)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 10, _safe(f"  {plan.get('name', 'Plan')}"), ln=True, fill=True)
        pdf.ln(3)

        # ── Description
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(80, 80, 80)
        pdf.multi_cell(0, 6, _safe(plan.get("description", "")))
        pdf.ln(4)

        # ── Estimates grid (4 boxes side by side)
        labels = ["Total Cost", "Effort", "Team Size", "Complexity"]
        values = [
            estimates.get("total_cost_usd", "-"),
            estimates.get("effort_hours",   "-"),
            estimates.get("team_size",      "-"),
            estimates.get("complexity",     "-"),
        ]
        col_w   = (pdf.w - pdf.l_margin - pdf.r_margin) / 4
        box_h   = 16

        for i, (lbl, val) in enumerate(zip(labels, values)):
            x = pdf.l_margin + i * col_w
            y = pdf.get_y()

            pdf.set_xy(x, y)
            pdf.set_fill_color(249, 250, 251)
            pdf.set_draw_color(220, 220, 220)
            pdf.set_line_width(0.3)
            pdf.rect(x, y, col_w - 1, box_h, style="FD")

            # label
            pdf.set_xy(x + 2, y + 2)
            pdf.set_font("Helvetica", "", 7)
            pdf.set_text_color(140, 140, 140)
            pdf.cell(col_w - 3, 4, lbl.upper())

            # value
            pdf.set_xy(x + 2, y + 7)
            pdf.set_font("Helvetica", "B", 9)
            pdf.set_text_color(17, 17, 17)
            pdf.cell(col_w - 3, 6, _safe(val))

        pdf.ln(box_h + 4)

        # ── Timeline section
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(140, 140, 140)
        pdf.cell(0, 6, "TIMELINE", ln=True)
        pdf.set_draw_color(240, 240, 240)
        pdf.set_line_width(0.3)
        pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
        pdf.ln(3)

        for step in timeline:
            # dot
            pdf.set_fill_color(17, 17, 17)
            cx = pdf.l_margin + 2
            cy = pdf.get_y() + 3
            pdf.ellipse(cx, cy, 2, 2, style="F")

            # phase name + detail
            pdf.set_xy(pdf.l_margin + 7, pdf.get_y())
            pdf.set_font("Helvetica", "B", 9)
            pdf.set_text_color(17, 17, 17)
            phase_text = _safe(step.get("phase", ""))
            pdf.cell(50, 5, phase_text)

            pdf.set_font("Helvetica", "", 9)
            pdf.set_text_color(80, 80, 80)
            detail_text = _safe(step.get("detail", ""))
            pdf.multi_cell(0, 5, detail_text)

            # duration tag
            pdf.set_font("Helvetica", "I", 8)
            pdf.set_text_color(140, 140, 140)
            pdf.set_x(pdf.l_margin + 7)
            pdf.cell(0, 4, _safe(step.get("duration", "")), ln=True)
            pdf.ln(1)

        pdf.ln(3)

        # ── Resources section
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(140, 140, 140)
        pdf.cell(0, 6, "RESOURCES", ln=True)
        pdf.set_draw_color(240, 240, 240)
        pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
        pdf.ln(3)

        res_sections = [
            ("Roles",  resources.get("roles",  [])),
            ("Tools",  resources.get("tools",  [])),
            ("Skills", resources.get("skills", [])),
        ]

        for res_label, items in res_sections:
            pdf.set_font("Helvetica", "B", 8)
            pdf.set_text_color(17, 17, 17)
            pdf.cell(20, 5, res_label + ":")

            pdf.set_font("Helvetica", "", 8)
            pdf.set_text_color(80, 80, 80)
            pdf.multi_cell(0, 5, _safe("  |  ".join(items)))

        pdf.ln(6)

        # divider between plans
        if idx < len(data.get("plans", [])) - 1:
            pdf.set_draw_color(200, 200, 200)
            pdf.set_line_width(0.5)
            pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
            pdf.ln(8)

    # Return as bytes
    return bytes(pdf.output())