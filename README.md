# Advent of Code

Daily log and solutions for Advent of Code.

## Setup

1. Copy `.env.example` to `.env`:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Fill in `AOC_SESSION` (from `adventofcode.com` cookie `session` in browser DevTools) and `AOC_USER_AGENT` in `.env`.

## Usage

Fetch today's puzzle (`day_XX/problem.md` and `day_XX/input.txt`):
```powershell
python fetch_day.py
```

Fetch a specific day (or year):
```powershell
python fetch_day.py 1
python fetch_day.py 1 --year 2026
```

After solving Part 1 on the website, run the script again to update `day_XX/problem.md` with Part 2:
```powershell
python fetch_day.py
```

Pass `--force` if you want to overwrite both `problem.md` and `input.txt`:
```powershell
python fetch_day.py --force
```
