import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

# Data Setup
categories = ["DevOps", "Network", "Security", "Backend", "Database", "Cloud", "CI/CD"]
priorities = ["Low", "Medium", "High", "Critical"]
services = ["Kubernetes", "Docker", "VPN", "AWS EC2", "PostgreSQL", "Jenkins", "Nginx"]
environments = ["Production", "Staging", "Development"]
statuses = ["Open", "In Progress", "Resolved", "Escalated"]

root_causes = [
    "Memory leak", "DNS misconfiguration", "Expired token",
    "Port conflict", "High CPU usage", "Dependency mismatch",
    "Network latency", "Incorrect config", "Database overload"
]

fix_types = [
    "Restart service", "Config update", "Scaling resources",
    "Patch deployment", "Credential reset", "Network reset"
]

issue_templates = [
    {
        "summary": "Kubernetes pod restarting frequently",
        "description": "Pods in {env} cluster restarting every few minutes. Logs indicate crash loop.",
        "resolution": "Analyzed logs, fixed memory issue, updated deployment."
    },
    {
        "summary": "VPN connection failure",
        "description": "Users unable to connect to VPN in {env}. Timeout observed.",
        "resolution": "Reset gateway and updated DNS settings."
    },
    {
        "summary": "API returning 500 error",
        "description": "Internal API failing under load in {env}.",
        "resolution": "Fixed backend exception and optimized error handling."
    },
    {
        "summary": "Database connection timeout",
        "description": "PostgreSQL connections timing out during peak usage.",
        "resolution": "Increased pool size and optimized queries."
    },
    {
        "summary": "CI/CD pipeline failure",
        "description": "Pipeline failing during build stage due to dependency errors.",
        "resolution": "Updated dependencies and fixed build config."
    }
]

def random_date():
    return datetime.now() - timedelta(days=random.randint(0, 120))

def generate_ticket(i):
    template = random.choice(issue_templates)
    env = random.choice(environments)

    ambiguity = random.choice(["low", "medium", "high"])

    # introduce noisy / vague tickets
    if ambiguity == "high":
        summary = random.choice([
            "system not working",
            "issue in service",
            "something broke",
            "urgent fix needed"
        ])
    else:
        summary = template["summary"]

    related = "|".join([f"T{random.randint(1,999):05d}" for _ in range(3)])

    return [
        f"T{i:05d}",
        summary,
        template["description"].format(env=env),
        template["resolution"],
        random.choice(categories),
        random.choice(priorities),
        random.choice(services),
        env,
        random.choice(statuses),
        random.choice(root_causes),
        random.choice(fix_types),
        random.choice(["easy", "medium", "hard"]),
        ambiguity,
        related,
        random_date().strftime("%Y-%m-%d")
    ]

# Ensure directory exists
Path("data/tickets").mkdir(parents=True, exist_ok=True)

with open("data/tickets/advanced_tickets.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "ticket_id","issue_summary","detailed_description","resolution",
        "category","priority","service","environment","status",
        "root_cause","fix_type","difficulty","ambiguity","related_tickets","created_at"
    ])

    for i in range(1, 1001):
        writer.writerow(generate_ticket(i))

print("✅ advanced_tickets.csv generated with 1000 records")
