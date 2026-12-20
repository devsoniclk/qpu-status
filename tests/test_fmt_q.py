from qpu_status.cli import fmt_q


def test_a_missing_queue_time_is_a_dash():
    assert fmt_q(None) == "-"


def test_queue_times_under_two_minutes_are_reported_in_seconds():
    assert fmt_q(0) == "0s"
    assert fmt_q(119) == "119s"


def test_queue_times_under_two_hours_are_reported_in_minutes():
    assert fmt_q(120) == "2m"
    assert fmt_q(7199) == "120m"


def test_queue_times_of_two_hours_or_more_are_reported_in_hours():
    assert fmt_q(7200) == "2.0h"
    assert fmt_q(9000) == "2.5h"
