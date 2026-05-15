"""
tests/test_agent.py — Tests for the ReAct agent orchestrator.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))


class TestAgentOrchestrator:
    def test_agent_returns_response(self):
        from backend.agent.orchestrator import AgentResponse, get_agent
        agent = get_agent()
        response = agent.run(query="What is Docker?", session_id="test-agent-1")

        assert isinstance(response, AgentResponse)
        assert isinstance(response.answer, str)
        assert len(response.answer) > 0
        assert isinstance(response.citations, list)
        assert 0.0 <= response.confidence <= 1.0
        assert response.escalation is not None
        assert response.session_id == "test-agent-1"

    def test_agent_mock_mode(self):
        from backend.agent.orchestrator import get_agent
        agent = get_agent()
        response = agent.run(query="How to restart k8s pod?", session_id="test-agent-2")

        # In mock mode, answer should contain mock indication or content
        assert isinstance(response.answer, str)
        assert len(response.answer) > 10


class TestConversationMemory:
    def test_memory_add_and_retrieve(self):
        from backend.agent.memory import get_memory_store
        store = get_memory_store()
        mem = store.get("test-mem-1")

        mem.add_exchange("What is Kubernetes?", "Kubernetes is a container orchestrator.")
        history = mem.get_history()

        assert len(history) == 2
        assert history[0]["role"] == "user"
        assert history[1]["role"] == "assistant"

    def test_memory_window(self):
        from backend.agent.memory import ConversationMemory
        mem = ConversationMemory(k=2)

        mem.add_exchange("Q1", "A1")
        mem.add_exchange("Q2", "A2")
        mem.add_exchange("Q3", "A3")  # Should evict Q1/A1

        history = mem.get_history()
        assert len(history) == 4  # k=2, so 2 exchanges = 4 messages
        assert history[0]["content"] == "Q2"

    def test_memory_format(self):
        from backend.agent.memory import ConversationMemory
        mem = ConversationMemory(k=3)
        mem.add_exchange("Hello", "Hi there!")

        formatted = mem.format_for_prompt()
        assert "User: Hello" in formatted
        assert "Assistant: Hi there!" in formatted

    def test_session_isolation(self):
        from backend.agent.memory import get_memory_store
        store = get_memory_store()

        mem_a = store.get("session-a")
        mem_b = store.get("session-b")

        mem_a.add_exchange("Q for A", "A for A")
        mem_b.add_exchange("Q for B", "A for B")

        assert mem_a.get_history()[0]["content"] == "Q for A"
        assert mem_b.get_history()[0]["content"] == "Q for B"
