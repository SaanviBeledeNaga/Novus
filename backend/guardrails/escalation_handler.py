"""
backend/guardrails/escalation_handler.py — Concrete escalation actions (Ticketing & Notifications).
"""
import logging
import csv
import uuid
import os
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

# In a real app, this would be a database. For demo, we use a specialized CSV.
TICKETS_FILE = Path("data/tickets/escalations_log.csv")

def handle_real_escalation(query: str, reason: str, tier: str, confidence: float):
    """
    Executes the actual 'Expert Connection' workflow:
    1. Generates a real ticket in the system log.
    2. Simulates a Slack/Webhook notification to the engineering team.
    """
    # 1. Create Ticket in 'System'
    ticket_id = create_system_ticket(query, reason, tier, confidence)
    
    # 2. Notify Engineering Channel (Slack Simulation)
    send_slack_alert(ticket_id, query, reason, tier)
    
    return ticket_id

def create_system_ticket(query: str, reason: str, tier: str, confidence: float) -> str:
    """Writes the escalation to a CSV tracking file."""
    TICKETS_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    file_exists = TICKETS_FILE.exists()
    ticket_id = f"NV-{uuid.uuid4().hex[:6].upper()}"
    
    try:
        with open(TICKETS_FILE, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(["ticket_id", "timestamp", "query", "reason", "tier", "confidence", "status"])
            
            writer.writerow([
                ticket_id,
                datetime.now().isoformat(),
                query,
                reason,
                tier,
                round(confidence, 2),
                "OPEN"
            ])
        logger.info(f"✅ SYSTEM TICKET CREATED: {ticket_id} (Reason: {reason})")
        return ticket_id
    except Exception as e:
        logger.error(f"❌ Failed to create system ticket: {e}")
        return f"TEMP-{uuid.uuid4().hex[:4].upper()}"

def send_slack_alert(ticket_id: str, query: str, reason: str, tier: str):
    """Simulates sending a Slack webhook notification."""
    slack_msg = f"""
🚨 *NOVUS ESCALATION TRIGGERED* 🚨
-----------------------------------------
*Ticket ID:* `{ticket_id}`
*Severity:* `{tier}`
*Reason:* {reason}
*User Query:* "{query}"
-----------------------------------------
👉 [View Session Context](http://localhost:5173/admin/sessions/{ticket_id})
    """
    
    # Simulation: Log it with special formatting
    logger.info("----------------------------------------------------------------")
    logger.info("📡 [OUTBOUND] DISPATCHING SLACK WEBHOOK NOTIFICATION...")
    logger.info(slack_msg)
    logger.info("----------------------------------------------------------------")
    
    # Real implementation would be:
    # requests.post(os.getenv("SLACK_WEBHOOK_URL"), json={"text": slack_msg})
