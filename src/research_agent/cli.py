import argparse

from research_agent import agent


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="research",
        description="Ask a research question; Claude searches Wikipedia or answers from knowledge.",
    )
    parser.add_argument("question", help="The question to research")
    args = parser.parse_args()

    answer = agent.run(args.question)
    print(answer)


if __name__ == "__main__":
    main()
