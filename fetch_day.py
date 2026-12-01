#!/usr/bin/env python3
"""Fetch Advent of Code problem descriptions and puzzle inputs into day_XX/ folders."""

from __future__ import annotations

import argparse
from datetime import datetime
from html.parser import HTMLParser
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE_URL = "https://adventofcode.com"
DEFAULT_USER_AGENT = "advent-of-code-local-fetcher (set AOC_USER_AGENT in .env)"


def load_dotenv(env_path: Path) -> None:
    """Load key=value pairs from a .env file into os.environ without overwriting existing vars."""
    if not env_path.is_file():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


class AocArticleParser(HTMLParser):
    """Extract <article class='day-desc'> blocks from an AoC page and render as Markdown."""

    def __init__(self, base_url: str = BASE_URL) -> None:
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.articles: list[str] = []
        self._in_article = False
        self._article_depth = 0
        self._buf: list[str] = []
        self._in_pre = False
        self._in_code = False
        self._list_depth = 0
        self._link_href: str | None = None
        self._link_text: list[str] = []

    def _emit(self, text: str) -> None:
        if self._link_href is not None:
            self._link_text.append(text)
        else:
            self._buf.append(text)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        classes = (attr_map.get("class") or "").split()

        if tag == "article" and "day-desc" in classes:
            self._in_article = True
            self._article_depth = 1
            self._buf = []
            return

        if not self._in_article:
            return

        if tag == "article":
            self._article_depth += 1
            return

        if tag == "h2":
            self._emit("## ")
        elif tag == "p":
            pass
        elif tag == "pre":
            self._in_pre = True
            self._emit("\n```\n")
        elif tag == "code":
            self._in_code = True
            if not self._in_pre:
                self._emit("`")
        elif tag == "em":
            if not self._in_pre and not self._in_code:
                self._emit("**")
        elif tag == "ul":
            self._list_depth += 1
            self._emit("\n")
        elif tag == "li":
            indent = "  " * max(0, self._list_depth - 1)
            self._emit(f"{indent}- ")
        elif tag == "a":
            href = attr_map.get("href") or ""
            self._link_href = urllib.parse.urljoin(self.base_url, href)
            self._link_text = []
        elif tag == "br":
            self._emit("\n")

    def handle_endtag(self, tag: str) -> None:
        if not self._in_article:
            return

        if tag == "article":
            self._article_depth -= 1
            if self._article_depth <= 0:
                self._in_article = False
                rendered = re.sub(r"\n{3,}", "\n\n", "".join(self._buf)).strip()
                if rendered:
                    self.articles.append(rendered)
            return

        if tag == "h2":
            self._emit("\n\n")
        elif tag == "p":
            self._emit("\n\n")
        elif tag == "pre":
            if not (self._buf and self._buf[-1].endswith("\n")):
                self._emit("\n")
            self._emit("```\n\n")
            self._in_pre = False
        elif tag == "code":
            if not self._in_pre:
                self._emit("`")
            self._in_code = False
        elif tag == "em":
            if not self._in_pre and not self._in_code:
                self._emit("**")
        elif tag == "ul":
            self._list_depth = max(0, self._list_depth - 1)
            if self._list_depth == 0:
                self._emit("\n")
        elif tag == "li":
            self._emit("\n")
        elif tag == "a":
            href = self._link_href or ""
            label = "".join(self._link_text).strip() or href
            self._link_href = None
            self._link_text = []
            self._emit(f"[{label}]({href})")

    def handle_data(self, data: str) -> None:
        if not self._in_article:
            return
        if not self._in_pre and self._link_href is None:
            if not self._buf or self._buf[-1].endswith("\n"):
                data = data.lstrip()
            if not data:
                return
        self._emit(data)


def fetch_url(url: str, session: str, user_agent: str) -> str:
    """Perform an authenticated GET request to adventofcode.com."""
    req = urllib.request.Request(
        url,
        headers={
            "Cookie": f"session={session}",
            "User-Agent": user_agent,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise RuntimeError(
                f"Not available yet (HTTP 404) at {url}. "
                "Check the year/day or wait until the puzzle unlocks."
            ) from exc
        if exc.code in (400, 401, 403, 500):
            raise RuntimeError(
                f"Request failed with HTTP {exc.code} at {url}. "
                "Your AOC_SESSION cookie may be missing or expired."
            ) from exc
        raise RuntimeError(f"HTTP {exc.code} fetching {url}: {exc.reason}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error fetching {url}: {exc.reason}") from exc


def html_to_markdown(html: str, year: int, day: int) -> str:
    """Extract all problem parts from the day's HTML page and format as Markdown."""
    parser = AocArticleParser()
    parser.feed(html)
    parser.close()

    if not parser.articles:
        raise RuntimeError(
            "Could not find problem content (<article class='day-desc'>) in response."
        )

    header = f"<!-- Source: {BASE_URL}/{year}/day/{day} -->\n\n"
    return header + "\n\n---\n\n".join(parser.articles) + "\n"


def resolve_target_date(day_arg: int | None, year_arg: int | None) -> tuple[int, int]:
    """Determine target (year, day) from CLI args or local date."""
    now = datetime.now()
    env_year = os.environ.get("AOC_YEAR")
    year = year_arg or (int(env_year) if env_year else now.year)

    if day_arg is not None:
        day = day_arg
    else:
        if now.month != 12:
            raise RuntimeError(
                f"Today is {now:%Y-%m-%d} (not December). Pass a day explicitly, e.g. `python fetch_day.py 1`."
            )
        day = now.day

    if not 1 <= day <= 25:
        raise RuntimeError(f"Day must be between 1 and 25, got {day}.")

    return year, day


def fetch_day(base_dir: Path, year: int, day: int, force: bool = False) -> None:
    """Fetch problem.md and input.txt for the given year/day into base_dir/day_XX."""
    session = os.environ.get("AOC_SESSION", "").strip()
    if not session or session == "your_session_cookie_here":
        raise RuntimeError(
            "AOC_SESSION is not set. Copy .env.example to .env and add your Advent of Code session cookie."
        )

    user_agent = os.environ.get("AOC_USER_AGENT", "").strip() or DEFAULT_USER_AGENT

    day_dir = base_dir / f"day_{day:02d}"
    day_dir.mkdir(parents=True, exist_ok=True)

    problem_path = day_dir / "problem.md"
    input_path = day_dir / "input.txt"

    # Update problem.md if missing, forced, or Part Two isn't fetched yet.
    existing_problem = problem_path.read_text(encoding="utf-8") if problem_path.is_file() else ""
    if force or not existing_problem or "--- Part Two ---" not in existing_problem:
        problem_url = f"{BASE_URL}/{year}/day/{day}"
        html = fetch_url(problem_url, session=session, user_agent=user_agent)
        markdown = html_to_markdown(html, year=year, day=day)
        problem_path.write_text(markdown, encoding="utf-8")
        parts = "Part 1 & Part 2" if "--- Part Two ---" in markdown else "Part 1"
        print(f"[ok] Saved {problem_path.relative_to(base_dir)} ({parts})")
    else:
        print(f"[skip] {problem_path.relative_to(base_dir)} already has Part 1 & Part 2 (use --force to overwrite)")

    # Cache input.txt locally so repeated runs don't re-hit the input endpoint unnecessarily.
    if force or not input_path.is_file() or input_path.stat().st_size == 0:
        input_url = f"{BASE_URL}/{year}/day/{day}/input"
        puzzle_input = fetch_url(input_url, session=session, user_agent=user_agent)
        if "Please log in to get your puzzle input." in puzzle_input:
            raise RuntimeError(
                "Advent of Code asked to log in. Your AOC_SESSION cookie is invalid or expired."
            )
        input_path.write_text(puzzle_input, encoding="utf-8")
        print(f"[ok] Saved {input_path.relative_to(base_dir)} ({len(puzzle_input.splitlines())} lines)")
    else:
        print(f"[skip] {input_path.relative_to(base_dir)} already exists (use --force to re-download)")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Download Advent of Code problem.md and input.txt into day_XX/."
    )
    parser.add_argument(
        "day",
        nargs="?",
        type=int,
        help="Day number (1-25). Defaults to today's day in December.",
    )
    parser.add_argument(
        "-y",
        "--year",
        type=int,
        help="AoC event year (defaults to AOC_YEAR in .env or current year).",
    )
    parser.add_argument(
        "-f",
        "--force",
        action="store_true",
        help="Re-download and overwrite existing problem.md and input.txt.",
    )
    args = parser.parse_args()

    base_dir = Path(__file__).resolve().parent
    load_dotenv(base_dir / ".env")

    try:
        year, day = resolve_target_date(args.day, args.year)
        fetch_day(base_dir=base_dir, year=year, day=day, force=args.force)
    except RuntimeError as exc:
        print(f"[error] {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
