import os

import pytest

from mydb.database import Database


# every test gets its own folder, the segments are saved inside
@pytest.fixture
def folder(tmp_path):
    return str(tmp_path / "db")


# small helpers, so the tests are shorter
def segment_names(folder):
    if not os.path.exists(folder):
        return []
    names = []
    for name in os.listdir(folder):
        if name.startswith("segment-"):
            names.append(name)
    return sorted(names)


def read_segment(folder, name):
    with open(os.path.join(folder, name), "r", encoding="utf-8", newline="\n") as f:
        contenido = f.read()
    return contenido


# "a,1\n" is 4 bytes, so with a maximum of 8 bytes there are 2 lines in a segment

def test_first_write_creates_first_segment(folder):
    db = Database(folder, max_segment_size=8)
    db.set("a", "1")
    assert segment_names(folder) == ["segment-000001.log"]


def test_segment_closes_when_it_is_full(folder):
    db = Database(folder, max_segment_size=8)
    db.set("a", "1")
    db.set("b", "2")
    db.set("c", "3")
    assert segment_names(folder) == ["segment-000001.log", "segment-000002.log"]
    assert read_segment(folder, "segment-000001.log") == "a,1\nb,2\n"
    assert read_segment(folder, "segment-000002.log") == "c,3\n"


def test_closed_segment_is_never_written_again(folder):
    db = Database(folder, max_segment_size=8)
    db.set("a", "1")
    db.set("b", "2")
    db.set("c", "3")
    db.set("a", "4")
    # "a" changed, but segment 2 is not full yet, so there is no merge.
    # The old lines are still there and nothing was added at the end
    assert read_segment(folder, "segment-000001.log") == "a,1\nb,2\n"


def test_delete_only_writes_in_active_segment(folder):
    # 20 bytes: segment 1 has 5 lines, and the tombstone (14 bytes)
    # fits in segment 2, so no new segment is opened and there is no merge
    db = Database(folder, max_segment_size=20)
    for key in ["a", "b", "c", "d", "e", "f"]:
        db.set(key, "1")
    db.delete("b")
    assert read_segment(folder, "segment-000001.log") == "a,1\nb,1\nc,1\nd,1\ne,1\n"
    assert read_segment(folder, "segment-000002.log") == "f,1\nb,__DELETED__\n"
    assert db.get("b") is None


def test_size_is_in_bytes_not_characters(folder):
    # "ñ,1\n" is 4 characters but 5 bytes
    db = Database(folder, max_segment_size=8)
    db.set("ñ", "1")
    db.set("ö", "2")
    assert len(segment_names(folder)) == 2


def test_line_bigger_than_maximum_goes_alone(folder):
    db = Database(folder, max_segment_size=8)
    db.set("big", "x" * 30)
    db.set("a", "1")
    assert db.get("big") == "x" * 30
    assert read_segment(folder, "segment-000002.log") == "a,1\n"


def test_get_in_closed_segment(folder):
    db = Database(folder, max_segment_size=8)
    db.set("a", "1")
    db.set("b", "2")
    db.set("c", "3")
    # "a" is now in a closed segment
    assert db.get("a") == "1"
    assert db.get("c") == "3"


def test_index_saves_segment_and_position(folder):
    db = Database(folder, max_segment_size=8)
    db.set("a", "1")
    db.set("b", "2")
    db.set("c", "3")
    assert db.index["b"] == ("segment-000001.log", 4)
    assert db.index["c"] == ("segment-000002.log", 0)


def test_overwrite_in_newer_segment(folder):
    db = Database(folder, max_segment_size=8)
    db.set("a", "1")
    db.set("b", "2")
    db.set("a", "3")
    assert db.get("a") == "3"


def test_rebuild_index_oldest_to_newest(folder):
    db = Database(folder, max_segment_size=8)
    db.set("a", "1")
    db.set("b", "2")
    db.set("a", "3")
    db2 = Database(folder, max_segment_size=8)
    assert db2.get("a") == "3"
    assert db2.get("b") == "2"


def test_tombstone_in_newer_segment_hides_old_value(folder):
    db = Database(folder, max_segment_size=8)
    db.set("a", "1")
    db.set("b", "2")
    db.delete("a")
    db2 = Database(folder, max_segment_size=8)
    assert db2.get("a") is None
    assert db2.get("b") == "2"


def test_keep_writing_after_restart(folder):
    db = Database(folder, max_segment_size=8)
    db.set("a", "1")
    db.set("b", "2")
    db.set("c", "3")
    db2 = Database(folder, max_segment_size=8)
    db2.set("d", "4")
    # "c" is in the last segment, so "d" goes there too and then it is full
    assert read_segment(folder, "segment-000002.log") == "c,3\nd,4\n"
    db2.set("e", "5")
    assert segment_names(folder)[-1] == "segment-000003.log"


def test_list_with_several_segments(folder):
    db = Database(folder, max_segment_size=8)
    db.set("a", "1")
    db.set("b", "2")
    db.set("c", "3")
    db.set("b", "4")
    db.delete("a")
    assert db.list() == {"b": "4", "c": "3"}


def test_delete_no_existent_key_does_not_open_new_segment(folder):
    db = Database(folder, max_segment_size=8)
    db.set("a", "1")
    db.set("b", "2")
    db.delete("nada")
    assert segment_names(folder) == ["segment-000001.log"]


def test_default_maximum_is_one_mib(folder):
    db = Database(folder)
    assert db.max_segment_size == 1048576
