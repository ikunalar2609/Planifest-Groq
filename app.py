import os
import json
import re
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")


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
        {{"phase": "Discovery & Scoping",   "duration": "Week 1–2", "detail": "Requirements gathering, stakeholder interviews, tech selection."}},
        {{"phase": "Design & Architecture", "duration": "Week 3",   "detail": "System design, wireframes, database schema."}},
        {{"phase": "Development Sprint 1",  "duration": "Week 4–6", "detail": "Core feature set implementation."}},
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
        "total_cost_usd": "e.g. $20,000 – $30,000",
        "effort_hours": "e.g. 600 hrs",
        "team_size": "e.g. 5 people",
        "complexity": "Medium"
      }},
      "timeline": [
        {{"phase": "Discovery & Planning",   "duration": "Week 1–2",   "detail": "Deep-dive scoping, risk analysis, sprint planning."}},
        {{"phase": "UX & Architecture",      "duration": "Week 3–4",   "detail": "Full UX flow, scalable backend architecture."}},
        {{"phase": "Sprint 1 – Core",        "duration": "Week 5–8",   "detail": "Primary features, API integrations."}},
        {{"phase": "Sprint 2 – Enhancement", "duration": "Week 9–12",  "detail": "Advanced features, performance tuning."}},
        {{"phase": "QA & Security",          "duration": "Week 13–14", "detail": "Load testing, security audit, compliance check."}},
        {{"phase": "Go-Live",                "duration": "Week 15–16", "detail": "Staged rollout, monitoring setup, team training."}}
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
        "total_cost_usd": "e.g. $60,000 – $100,000",
        "effort_hours": "e.g. 1,800 hrs",
        "team_size": "e.g. 10+ people",
        "complexity": "High"
      }},
      "timeline": [
        {{"phase": "Strategy & Discovery",  "duration": "Month 1",    "detail": "Executive alignment, detailed RFP, vendor selection."}},
        {{"phase": "Architecture & Design", "duration": "Month 2",    "detail": "Enterprise architecture, security model, data governance."}},
        {{"phase": "Development Phase 1",   "duration": "Month 3–5",  "detail": "Foundation and core platform build."}},
        {{"phase": "Development Phase 2",   "duration": "Month 6–8",  "detail": "Advanced modules, integrations, AI features."}},
        {{"phase": "Testing & Compliance",  "duration": "Month 9–10", "detail": "Penetration testing, compliance audits, UAT."}},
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
    """Main function: build prompt → call API → parse → return dict."""
    prompt = build_prompt(name, tech, start, duration, desc)
    raw    = call_groq(prompt)
    return parse_plan(raw)