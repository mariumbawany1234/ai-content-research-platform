"""CLI entrypoint for the AI Content Research Platform."""

from __future__ import annotations

import argparse
import sys

from pipeline.content_pipeline import PipelineError, run_pipeline


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the CrewAI multi-agent AI Content Research Platform."
    )
    parser.add_argument(
        "topic",
        nargs="?",
        help="Topic to research and generate an article about.",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress verbose CrewAI step logs.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv if argv is not None else sys.argv[1:])

    try:
        topic = args.topic if args.topic else input("Enter topic: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nCancelled by user.")
        return 1

    if not topic:
        print("Error: Please enter a non-empty topic.", file=sys.stderr)
        return 1

    try:
        output = run_pipeline(topic=topic, verbose=not args.quiet, save_output=True)
    except (ValueError, EnvironmentError, PipelineError) as exc:
        print(f"\nError: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nExecution interrupted by user.", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"\nUnexpected error: {exc}", file=sys.stderr)
        return 1

    print("\n\n========== FINAL ARTICLE ==========\n")
    print(output["article"])

    if output.get("output_path"):
        print(f"\n[Saved article to: {output['output_path']}]")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
