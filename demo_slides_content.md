# Novus Demo: Screen Recording Slide Content

This document provides the overlay text or "slide" content to be used during the screen recording demonstration of the **Novus Enterprise Knowledge Copilot**.

---

## Slide 1: Welcome to Novus
**Screen: Welcome/Initialize Screen**

### Content:
*   **Title**: Novus: The Intelligence Layer for your Enterprise
*   **Subtext**: Transforming internal documentation and support tickets into actionable knowledge.
*   **Key Highlights**:
    *   **Agentic Orchestration**: Uses reasoning to plan multi-source searches.
    *   **Grounded Retrieval**: Answers are backed by citations, not hallucinations.
    *   **Real-time Ingestion**: Upload docs and get instant answers.

---

## Slide 2: High-Confidence Retrieval (Known Query)
**Screen: Chat Interface - User asking a technical IT question**

### Content:
*   **Scenario**: Resolving a standard IT request.
*   **Query**: *"How do I configure the company VPN on macOS?"*
*   **Key Message**: Novus performs a vector search across SOPs and past tickets.
*   **Visual Indicators**:
    *   **Citations**: Points directly to the "Network-SOP-2024" document.
    *   **Confidence**: Displays a high confidence score (e.g., 0.94).
    *   **Accuracy**: Provides precise, step-by-step instructions with no "fluff."

---

## Slide 3: Safe Escalation (Unknown Query)
**Screen: Chat Interface - User asking an out-of-scope or missing query**

### Content:
*   **Scenario**: Handling information gaps safely.
*   **Query**: *"What is the specific firewall rule for the legacy alpha-server?"*
*   **Key Message**: If no specific resolution is found, the system prioritizes safety over fabrication.
*   **Visual Indicators**:
    *   **Hallucination Guard**: Prevents the LLM from "guessing" the rule.
    *   **Low Confidence**: Triggers the **Human Escalation** protocol.
    *   **Escalation Banner**: Provides a direct "Talk to an Expert" button to prevent user frustration.
