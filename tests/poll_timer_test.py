import datetime
from unittest import mock

import pytest

from xai_sdk.poll_timer import PollTimer


def test_sleep_interval_counts_down():
    with mock.patch("xai_sdk.poll_timer.time.monotonic", side_effect=[100.0, 104.0]):
        timer = PollTimer(
            timeout=datetime.timedelta(seconds=10),
            interval=datetime.timedelta(seconds=20),
        )
        assert timer.sleep_interval_or_raise() == 6.0


def test_sleep_interval_is_capped_by_interval():
    with mock.patch("xai_sdk.poll_timer.time.monotonic", side_effect=[100.0, 101.0]):
        timer = PollTimer(
            timeout=datetime.timedelta(seconds=600),
            interval=datetime.timedelta(seconds=2),
        )
        assert timer.sleep_interval_or_raise() == 2.0


def test_timeout_raises_with_context():
    with mock.patch("xai_sdk.poll_timer.time.monotonic", side_effect=[100.0, 115.0]):
        timer = PollTimer(
            timeout=datetime.timedelta(seconds=10),
            interval=datetime.timedelta(seconds=1),
            context="waiting for document to be indexed",
        )
        with pytest.raises(TimeoutError, match="waiting for document to be indexed"):
            timer.sleep_interval_or_raise()


def test_wall_clock_jump_does_not_trigger_timeout():
    """A forward NTP/manual clock change must not consume the polling budget."""
    with (
        mock.patch("xai_sdk.poll_timer.time.time", side_effect=[100.0, 10_000.0]),
        mock.patch("xai_sdk.poll_timer.time.monotonic", side_effect=[100.0, 101.0]),
    ):
        timer = PollTimer(
            timeout=datetime.timedelta(seconds=10),
            interval=datetime.timedelta(seconds=20),
        )
        assert timer.sleep_interval_or_raise() == 9.0
