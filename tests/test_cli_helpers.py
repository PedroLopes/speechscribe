from datetime import datetime
from pathlib import Path

from speechscribe.cli import default_output_path


def test_default_output_path_uses_expected_date_and_original_stem():
    audio_path = Path("/tmp/meeting.notes.wav")
    now = datetime(2026, 6, 11, 9, 30)

    assert default_output_path(audio_path, now) == Path("/tmp/2026_06_11_meeting.notes.txt")
