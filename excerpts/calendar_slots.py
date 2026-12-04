"""Calendar: open meeting slots where every listed calendar is free.

From the Google connector (tools_calendar_extra.py). In production the search loop sits
inside the find-slots tool, after it has asked Google for everyone's busy times. It is
lifted into a function here with its lines unchanged: `busy` is that list of
(start, end) pairs and `input` is the tool's input.
"""
from datetime import datetime, timedelta


def _parse(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def find_slots(busy, input, tz):
    """Lifted: open slots of `input.duration_minutes`, on a 15-minute grid, inside working hours."""
    busy.sort()

    step = timedelta(minutes=15)
    dur = timedelta(minutes=input.duration_minutes)
    t = _parse(input.time_min).astimezone(tz)
    end = _parse(input.time_max).astimezone(tz)
    # round up to next 15 min
    t = t + (step - timedelta(minutes=t.minute % 15, seconds=t.second, microseconds=t.microsecond)) \
        if (t.minute % 15 or t.second) else t
    slots = []
    while t + dur <= end and len(slots) < input.max_slots:
        ok = (not input.weekdays_only or t.weekday() < 5) and \
             t.hour >= input.work_hours_start and \
             (t + dur).hour + ((t + dur).minute > 0) <= input.work_hours_end and \
             (t + dur).date() == t.date()
        if ok and not any(bs < t + dur and be > t for bs, be in busy):
            slots.append(t)
            t = t + dur
        else:
            t = t + step
    return slots
