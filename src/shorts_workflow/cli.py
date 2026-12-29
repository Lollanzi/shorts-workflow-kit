"""Command-line interface."""
from __future__ import annotations

import argparse
from pathlib import Path

from .core import add_item, analyse_csv, load_items, production_brief, set_status


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="shorts-workflow",
        description="Plan short-form videos and summarize YouTube Studio CSV exports."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="Add a video idea to the local library.")
    add.add_argument("--title", required=True)
    add.add_argument("--hook", default="")
    add.add_argument("--format", default="9:16")
    add.add_argument("--duration", type=int, default=30)

    sub.add_parser("list", help="List saved video ideas.")

    brief = sub.add_parser("brief", help="Export a production brief as Markdown.")
    brief.add_argument("id", type=int)
    brief.add_argument("--output", type=Path)

    status = sub.add_parser("status", help="Update a video's production status.")
    status.add_argument("id", type=int)
    status.add_argument("--status", required=True)

    report = sub.add_parser("report", help="Summarize a YouTube Studio CSV export.")
    report.add_argument("csv_file", type=Path)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    try:
        if args.command == "add":
            item = add_item(args.title, args.hook, args.format, args.duration)
            print(f"Added #{item['id']}: {item['title']}")
        elif args.command == "list":
            items = load_items()
            if not items:
                print("No ideas saved yet. Add one with: shorts-workflow add --title \"My idea\"")
            for item in items:
                print(f"#{item['id']} [{item.get('status', 'idea')}] {item['title']}")
        elif args.command == "brief":
            item = next((x for x in load_items() if int(x.get("id", -1)) == args.id), None)
            if item is None:
                raise KeyError(f"No video found with id {args.id}.")
            content = production_brief(item)
            if args.output:
                args.output.write_text(content, encoding="utf-8")
                print(f"Brief saved to {args.output}")
            else:
                print(content)
        elif args.command == "status":
            item = set_status(args.id, args.status)
            print(f"Updated #{item['id']} to {item['status']}")
        elif args.command == "report":
            report = analyse_csv(args.csv_file)
            print(f"Videos analysed: {report['video_count']}")
            print(f"Total views: {report['total_views']:,.0f}")
            print(f"Total likes: {report['total_likes']:,.0f}")
            print(f"Total comments: {report['total_comments']:,.0f}")
            print("\nTop videos:")
            for video in report["top_videos"]:
                print(f"- {video['title']}: {video['views']:,.0f} views")
    except (ValueError, KeyError, FileNotFoundError) as exc:
        raise SystemExit(f"Error: {exc}") from exc


if __name__ == "__main__":
    main()
