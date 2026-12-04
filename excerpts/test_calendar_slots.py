"""Tests for calendar_slots.py. Written for this excerpt; the production connector has none (see the README)."""
import unittest
from types import SimpleNamespace
from zoneinfo import ZoneInfo

from calendar_slots import _parse, find_slots

NY = ZoneInfo("America/New_York")


def ask(time_min, time_max, **kw):
    base = dict(duration_minutes=30, work_hours_start=9, work_hours_end=18, weekdays_only=True, max_slots=10)
    base.update(kw)
    return SimpleNamespace(time_min=time_min, time_max=time_max, **base)


def hhmm(slots):
    return [s.strftime("%a %H:%M") for s in slots]


class FindSlots(unittest.TestCase):
    def test_busy_time_is_never_offered(self):
        # GUARDS: proposing a time someone is already booked, here given in UTC as Google returns it.
        busy = [(_parse("2026-12-07T15:00:00Z"), _parse("2026-12-07T16:00:00Z"))]  # 10:00 to 11:00 in New York
        slots = find_slots(busy, ask("2026-12-07T08:50:00-05:00", "2026-12-07T18:00:00-05:00", max_slots=3), NY)
        self.assertEqual(hhmm(slots), ["Mon 09:00", "Mon 09:30", "Mon 11:00"])

    def test_start_rounds_up_to_the_grid(self):
        # GUARDS: odd start times such as 9:07 being proposed.
        slots = find_slots([], ask("2026-12-07T09:07:00-05:00", "2026-12-07T12:00:00-05:00", max_slots=1), NY)
        self.assertEqual(hhmm(slots), ["Mon 09:15"])

    def test_weekends_skipped_unless_asked(self):
        # GUARDS: a Saturday slot offered for a work meeting.
        window = ("2026-12-05T08:00:00-05:00", "2026-12-07T12:00:00-05:00")  # Saturday to Monday
        self.assertEqual(hhmm(find_slots([], ask(*window, max_slots=1), NY)), ["Mon 09:00"])
        self.assertEqual(hhmm(find_slots([], ask(*window, max_slots=1, weekdays_only=False), NY)), ["Sat 09:00"])

    def test_a_slot_must_end_inside_working_hours(self):
        # GUARDS: an hour-long meeting starting at 5:15 and running past six.
        late = ask("2026-12-07T17:15:00-05:00", "2026-12-07T23:00:00-05:00", duration_minutes=60)
        self.assertEqual(find_slots([], late, NY), [])
        on_the_hour = ask("2026-12-07T17:00:00-05:00", "2026-12-07T23:00:00-05:00", duration_minutes=60)
        self.assertEqual(hhmm(find_slots([], on_the_hour, NY)), ["Mon 17:00"])  # ending at 18:00 exactly is fine

    def test_never_runs_past_midnight_or_the_window(self):
        # GUARDS: a slot that ends the next day, or after the window the agent asked about.
        night = ask("2026-12-07T23:30:00-05:00", "2026-12-08T02:00:00-05:00", work_hours_start=0, work_hours_end=24)
        self.assertEqual(hhmm(find_slots([], night, NY))[:1], ["Tue 00:00"])  # 23:30 to 00:00 crosses midnight
        short = ask("2026-12-07T09:00:00-05:00", "2026-12-07T09:20:00-05:00")
        self.assertEqual(find_slots([], short, NY), [])

    def test_stops_at_max_slots(self):
        # GUARDS: a reply listing every free half hour of a fortnight.
        slots = find_slots([], ask("2026-12-07T09:00:00-05:00", "2026-12-18T18:00:00-05:00", max_slots=4), NY)
        self.assertEqual(len(slots), 4)


if __name__ == "__main__":
    unittest.main()
