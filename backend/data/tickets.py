import pandas as pd
import os
import logging
from pathlib import Path
from backend.config import get_settings

logger = logging.getLogger(__name__)

def search_tickets(query: str, top_k: int = 2):
    """
    Search the IT tickets CSV for similar issues.
    Matches your Phase 3 Requirement.
    """
    settings = get_settings()
    csv_path = Path(settings.tickets_csv_path)
    
    if not csv_path.exists():
        logger.warning("Ticket CSV not found at %s. Returning empty results.", csv_path)
        return []

    try:
        df = pd.read_csv(csv_path)
        # Better search: Count matches and sort
        query_words = set(query.lower().split())
        
        def calculate_score(row):
            text = f"{row.get('title', '')} {row.get('description', '')} {row.get('category', '')}".lower()
            return sum(1 for word in query_words if word in text)

        df['score'] = df.apply(calculate_score, axis=1)
        results = df[df['score'] > 0].sort_values(by='score', ascending=False).head(top_k)
        
        formatted_results = []
        for _, row in results.iterrows():
            formatted_results.append(f"Ticket #{row.get('ticket_id', '???')} [Doc ID: {row.get('document_id', 'N/A')}]: {row.get('description', '')} (Resolution: {row.get('resolution', 'N/A')})")
        
        return formatted_results
    except Exception as e:
        logger.error("Error searching tickets: %s", e)
        return []
