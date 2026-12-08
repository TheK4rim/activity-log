#!/usr/bin/env python3
"""Make 1 to 6 commits per day, each adding a line to activity.log.

Usage: python3 backfill.py START [END]

START and END are YYYY-MM-DD; END defaults to today and is never later than today.
Each day gets a random number of commits (fewer is likelier) at random times.
Commits are authored as $AUTHOR_NAME <$AUTHOR_EMAIL>. For them to show on a GitHub
contribution graph, that email must belong to the account (its noreply address,
ID+login@users.noreply.github.com, always does) and the repo must be the account's own.
Days already in activity.log are skipped, so a re-run only adds the missing days.
"""
import datetime as dt
import os
import random
import subprocess
import sys
from pathlib import Path

# Relative chance of a day getting 1, 2, 3, 4, 5 or 6 commits.
COMMITS_PER_DAY = {1: 30, 2: 25, 3: 20, 4: 12, 5: 8, 6: 5}


def commit_times(day: dt.date, now: dt.datetime) -> list[dt.datetime]:
    """Random, sorted commit times for one day, none later than now."""
    count = random.choices(list(COMMITS_PER_DAY), weights=list(COMMITS_PER_DAY.values()))[0]
    midnight = dt.datetime(day.year, day.month, day.day, tzinfo=dt.timezone.utc)
    if day == now.date():
        first, last = midnight, now
    else:
        # 10:00-14:00 UTC falls on the same calendar date in every time zone
        # from UTC-10 to UTC+10.
        first, last = midnight + dt.timedelta(hours=10), midnight + dt.timedelta(hours=14)
    span = int((last - first).total_seconds())
    return sorted(first + dt.timedelta(seconds=random.randint(0, span)) for _ in range(count))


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
    logged = {line[:10] for line in log.read_text().split()} if log.exists() else set()
    made = days = 0
    day = start
    while day <= end:
        if day.isoformat() not in logged:
            days += 1
            for when in commit_times(day, now):
                with log.open("a") as f:
                    f.write(f"{when:%Y-%m-%dT%H:%M:%SZ}\n")
                subprocess.run(["git", "add", log.name], check=True)
                stamp = f"{when:%Y-%m-%dT%H:%M:%S+0000}"
                message = f"Log {when:%Y-%m-%d %H:%M}" + (f"\n\n{trailer}" if trailer else "")
                env = {**os.environ, **author,
                       "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp}
                subprocess.run(["git", "commit", "-q", "-m", message], check=True, env=env)
                made += 1
        day += dt.timedelta(days=1)
    print(f"{made} commits made over {days} days, {start} to {end}")


if __name__ == "__main__":
    main()
