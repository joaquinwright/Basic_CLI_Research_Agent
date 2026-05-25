import argparse

from research_agent import agent


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="research",
        description="Ask a research question; Claude searches Wikipedia or answers from knowledge.",
    )
    parser.add_argument("question", help="The question to research")
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress tool-call trace output on stderr",
    )
    parser.add_argument(
        "--model", "-m",
        default=None,
        help="Override the Claude model (default: from config/env)",
    )
    args = parser.parse_args()

    answer = agent.run(args.question, model=args.model, verbose=not args.quiet)
    print(answer)


if __name__ == "__main__":
    main()
