import os

from mydb.database import Database

# With a maximum of 1 byte every write opens a new segment, so we know
# exactly when each merge happens.


def open_db(folder):
    return Database(folder, max_segment_size=1)


def test_tombstone_survives_merge_without_oldest_segment(tmp_path):
    # Arrange: segments 1-4 are already merged into 1-4 (generation 2)
    folder = str(tmp_path / "db")
    db = open_db(folder)
    for key in ["a", "b", "c", "d", "e"]:
        db.set(key, "1")
    db.delete("a")

    # Act: segment 7 opens, so 5 and 6 are merged without segment 1-4
    db.set("f", "1")
    restarted = open_db(folder)

    # Assert
    assert sorted(os.listdir(folder)) == [
        "segment-000001-000004.log",
        "segment-000005-000006.log",
        "segment-000007.log",
    ]
    assert restarted.get("a") is None


def test_tombstone_is_dropped_when_merge_includes_oldest_segment(tmp_path):
    # Arrange: same writes as above, plus segment 8
    folder = str(tmp_path / "db")
    db = open_db(folder)
    for key in ["a", "b", "c", "d", "e"]:
        db.set(key, "1")
    db.delete("a")
    db.set("f", "1")
    db.set("g", "1")

    # Act: 7+8 -> 7-8, then 5-6 + 7-8 -> 5-8, then 1-4 + 5-8 -> 1-8
    db.set("h", "1")
    restarted = open_db(folder)

    # Assert: no line for "a" is left, not even the tombstone
    assert sorted(os.listdir(folder)) == [
        "segment-000001-000008.log",
        "segment-000009.log",
    ]
    with open(os.path.join(folder, "segment-000001-000008.log"), encoding="utf-8") as f:
        assert f.read() == "b,1\nc,1\nd,1\ne,1\nf,1\ng,1\n"
    assert restarted.get("a") is None
