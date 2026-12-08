# activity-log

`activity.log` gets one line per day, each added in its own commit by [`backfill.py`](backfill.py).

To add the days since the last run, from a clone of this repo:

```bash
AUTHOR_NAME="K4rim" AUTHOR_EMAIL="316871559+TheK4rim@users.noreply.github.com" python3 backfill.py 2025-12-01
git push
```

Dates already in `activity.log` are skipped, so this only adds the missing days.
