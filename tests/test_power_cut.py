import os

import pytest

from mydb.database import Database


@pytest.fixture
def folder(tmp_path):
    return str(tmp_path / "db")


def write_segment(folder, name, content):
    # bytes, so we can cut a line or a character in the middle
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name), "wb") as f:
        f.write(content)


def test_half_written_line_is_ignored(folder):
    # Arrange
    write_segment(folder, "segment-000001.log", b"theme,dark\ncity,Par")

    # Act
    db = Database(folder)

    # Assert
    assert db.list() == {"theme": "dark"}


def test_write_after_half_written_line_survives_restart(folder):
    # Arrange
    write_segment(folder, "segment-000001.log", b"theme,dark\ncity,Par")
    db = Database(folder)

    # Act
    db.set("color", "blue")
    restarted = Database(folder)

    # Assert
    assert restarted.list() == {"theme": "dark", "color": "blue"}


def test_half_written_tombstone_keeps_old_value(folder):
    # Arrange
    write_segment(folder, "segment-000001.log", b"city,Paris\ncity,__DEL")

    # Act
    db = Database(folder)

    # Assert
    assert db.get("city") == "Paris"


def test_half_written_character_does_not_stop_startup(folder):
    # Arrange: "\xc3" is only the first byte of a two byte character
    write_segment(folder, "segment-000001.log", b"a,1\nb,\xc3")

    # Act
    db = Database(folder)

    # Assert
    assert db.list() == {"a": "1"}


def test_segment_with_only_a_half_written_line(folder):
    # Arrange
    write_segment(folder, "segment-000001.log", b"cit")
    db = Database(folder)

    # Act
    db.set("a", "1")

    # Assert
    assert Database(folder).list() == {"a": "1"}


def test_half_written_line_in_second_segment(folder):
    # Arrange
    write_segment(folder, "segment-000001.log", b"a,1\n")
    write_segment(folder, "segment-000002.log", b"b,2\nc,3")

    # Act
    db = Database(folder)

    # Assert
    assert db.list() == {"a": "1", "b": "2"}




def test_set_forces_the_line_to_disk(folder, monkeypatch):
    # Arrange
    db = Database(folder)
    calls = []
    monkeypatch.setattr(os, "fsync", calls.append)

    # Act
    db.set("theme", "dark")

    # Assert
    assert len(calls) == 1


def test_delete_forces_the_tombstone_to_disk(folder, monkeypatch):
    # Arrange
    db = Database(folder)
    db.set("theme", "dark")
    calls = []
    monkeypatch.setattr(os, "fsync", calls.append)

    # Act
    db.delete("theme")

    # Assert
    assert len(calls) == 1
