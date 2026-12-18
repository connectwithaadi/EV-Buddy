
"""Command-line interface for EV Buddy.

Run with: python main.py
"""

from ev_buddy.pipeline import ask, build_ev_buddy
from ev_buddy.logger import get_logger

logger = get_logger(__name__)


def main():

    logger.info("EV Buddy CLI started")

    print("=" * 60)
    print("             EV BUDDY")
    print("       Your Intelligent EV Assistant")
    print("=" * 60)

    print("\nInitializing EV Buddy...")

    agent = build_ev_buddy()

    print("\nEV Buddy is ready!\n")

    demo_questions = [
        "What is the difference between AC and DC charging?",
        "How does lithium-ion battery technology work?",
        "What factors affect electric vehicle range?",
    ]

    for question in demo_questions:

        print("=" * 60)
        print("QUESTION:", question)
        print("-" * 60)

        answer = ask(agent, question)

        print("EV BUDDY:", answer)
        print("=" * 60)
        print()

    logger.info("EV Buddy CLI finished")


if __name__ == "__main__":
    main()
