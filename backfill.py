#!/usr/bin/env python3
"""Make one commit per day, each adding that day's date to activity.log.

Usage: python3 backfill.py START [END]

START and END are YYYY-MM-DD; END defaults to today and is never later than today.
Commits are authored as $AUTHOR_NAME <$AUTHOR_EMAIL>. For them to show on a GitHub
contribution graph, that email must belong to the account (its noreply address,
ID+login@users.noreply.github.com, always does) and the repo must be the account's own.
Dates already in activity.log are skipped, so a re-run only adds the missing days.
"""
import datetime as dt
import os
import subprocess
import sys
from pathlib import Path


def main() -> None:
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    start = dt.date.fromisoformat(sys.argv[1])
    end = dt.date.fromisoformat(sys.argv[2]) if len(sys.argv) == 3 else now.date()
    end = min(end, now.date())
    author = {"GIT_AUTHOR_NAME": os.environ["AUTHOR_NAME"],
              "GIT_AUTHOR_EMAIL": os.environ["AUTHOR_EMAIL"]}
    trailer = os.environ.get("COMMIT_TRAILER", "")

    log = Path("activity.log")
    logged = set(log.read_text().split()) if log.exists() else set()
    made = 0
    day = start
    while day <= end:
        if day.isoformat() not in logged:
            # Noon UTC falls on the same calendar date in every time zone from UTC-11
            # to UTC+11; today's commit takes the current time so none is in the future.
            when = now if day == now.date() else dt.datetime(
                day.year, day.month, day.day, 12, tzinfo=dt.timezone.utc)
            stamp = when.strftime("%Y-%m-%dT%H:%M:%S+0000")
            with log.open("a") as f:
                f.write(day.isoformat() + "\n")
            subprocess.run(["git", "add", log.name], check=True)
            message = f"Log {day.isoformat()}" + (f"\n\n{trailer}" if trailer else "")
            env = {**os.environ, **author,
                   "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp}
            subprocess.run(["git", "commit", "-q", "-m", message], check=True, env=env)
            made += 1
        day += dt.timedelta(days=1)
    print(f"{made} commits made for {start} to {end}")


if __name__ == "__main__":
    main()
