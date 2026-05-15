import csv
import random
from pathlib import Path

TICKETS = [
    # Network
    ("IT-1001", "VPN Connection Timeout", "User unable to connect to VPN from home office. Error: 403 Forbidden.", "Network", "High", "Resolved", "Resolved by updating the user's Duo 2FA certificate and flushing local DNS cache.", "2024-01-10", "2024-01-11"),
    ("IT-1002", "Slow Wi-Fi in Conference Room B", "Multiple users reporting dropouts during Video Calls.", "Network", "Medium", "Resolved", "Upgraded firmware on AP-04 and adjusted signal strength to 5GHz priority.", "2024-01-12", "2024-01-12"),
    ("IT-1003", "Cannot access internal Jira", "Getting 'Site cannot be reached' on corporate network.", "Network", "High", "Resolved", "Fixed a routing table error on the secondary firewall node.", "2024-01-13", "2024-01-14"),
    
    # Software / Tools
    ("IT-2001", "Excel crashing on large files", "User reports Excel freezes when opening files > 100MB.", "Software", "Medium", "Resolved", "Increased virtual memory allocation and disabled 'Hardware Graphics Acceleration' in Office settings.", "2024-01-15", "2024-01-16"),
    ("IT-2002", "Slack notifications not appearing", "User missed several messages because desktop notifications are silent.", "Software", "Low", "Resolved", "Reset Slack cache and verified Windows Focus Assist settings were disabled.", "2024-01-17", "2024-01-17"),
    ("IT-2003", "License error in Adobe Creative Cloud", "User sees 'Trial Expired' despite active subscription.", "Software", "Medium", "Resolved", "Signed out of all devices and cleared the OOBE folder in AppData.", "2024-01-18", "2024-01-19"),
    
    # Hardware
    ("IT-3001", "Monitor flickering on Dell Dock", "Dual monitor setup flickers when charging laptop.", "Hardware", "Medium", "Resolved", "Replaced the Thunderbolt 3 cable with a high-bandwidth certified cable.", "2024-01-20", "2024-01-20"),
    ("IT-3002", "Laptop overheating and fan noise", "MacBook Pro fans running at max speed even with no apps open.", "Hardware", "Medium", "Resolved", "Performed SMC/NVRAM reset and cleaned dust from side vents using compressed air.", "2024-01-21", "2024-01-21"),
    ("IT-3003", "Logitech Mouse scroll wheel stuck", "Mechanical resistance when scrolling.", "Hardware", "Low", "Resolved", "Replaced hardware under warranty; physical debris found in sensor.", "2024-01-22", "2024-01-23"),
    
    # Security / Access
    ("IT-4001", "Password reset for CEO", "CEO locked out of AD account after travel.", "Security", "Urgent", "Resolved", "Verified identity via secure channel and performed manual unlock/reset in Active Directory.", "2024-01-24", "2024-01-24"),
    ("IT-4002", "Suspicious email reported", "User received 'Urgent Invoice' from unknown sender.", "Security", "Urgent", "Resolved", "Confirmed Phishing attempt. Purged email from all mailboxes and updated O365 Defender filters.", "2024-01-25", "2024-01-25"),
    ("IT-4003", "Request for folder access: Finance-2024", "Manager requesting read access for new hire.", "Access", "Medium", "Resolved", "Provisioned access via AD Group 'Finance_Read_Only' after approval workflow completion.", "2024-01-26", "2024-01-27"),
]

# Add more variety to reach "as many as possible"
TOPICS = ["VPN", "Email", "Printing", "Zoom", "Hardware", "Password", "Cloud", "Database"]
CATEGORIES = ["Network", "Software", "Hardware", "Security", "Access", "Infrastructure"]
ACTIONS = ["Reset", "Updated", "Replaced", "Fixed", "Configured", "Cleaned", "Provisioned"]

def generate_extra_tickets(count=40):
    extra = []
    for i in range(count):
        topic = random.choice(TOPICS)
        action = random.choice(ACTIONS)
        category = random.choice(CATEGORIES)
        t_id = f"IT-{5000 + i}"
        problem = f"User reports {topic} {random.choice(['failure', 'error', 'slowness', 'missing info'])}."
        solution = f"{action} the {topic} {random.choice(['settings', 'driver', 'cache', 'credentials', 'hardware'])}."
        created = f"2024-02-{random.randint(1,28):02}"
        resolved = f"2024-02-{random.randint(1,28):02}"
        extra.append((t_id, f"{topic} Issue", problem, category, "Medium", "Resolved", solution, created, resolved))
    return extra

def main():
    dest = Path("data/tickets/it_tickets.csv")
    dest.parent.mkdir(parents=True, exist_ok=True)
    
    all_tickets = TICKETS + generate_extra_tickets(60) # Total 72 tickets
    
    with open(dest, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ticket_id", "title", "description", "category", "priority", "status", "resolution", "created_at", "resolved_at"])
        writer.writerows(all_tickets)
        
    print(f"Generated {len(all_tickets)} high-fidelity IT tickets in {dest}")

if __name__ == "__main__":
    main()
