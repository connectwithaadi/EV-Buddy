"""Smoke test: confirms ask(agent, question) actually works end-to-end
before CI spends time/money on the full evaluation suite.

Builds the real agent (real Groq/Jina/Qdrant/Portkey calls) and asks it one
question - this is deliberately an integration check, not a mocked unit test.
"""

from ev_buddy.pipeline import ask, build_ev_buddy

def test_ask_returns_a_real_answer():
    agent = build_ev_buddy()
    answer = ask(agent, "How many days of paid annual leave do I get per year?")

    assert isinstance(answer, str)
    assert answer.strip() != ""
