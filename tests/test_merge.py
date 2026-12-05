import os

import pytest

from mydb.database import Database

# "a,1\n" is 4 bytes, so with a maximum of 16 bytes there are 4 lines in a
# segment, like the paper example from the slides


@pytest.fixture
def folder(tmp_path):
    return str(tmp_path / "db")


def segment_names(folder):
    return sorted(os.listdir(folder))


def write_file(folder, name, content):
    os.makedirs(folder, exist_ok=True)
    f = open(os.path.join(folder, name), "w", encoding="utf-8", newline="\n")
    f.write(content)
    f.close()


def test_paper_example(folder):
    # Arrange
    db = Database(folder, max_segment_size=16)

    # Act: 4 full segments and the first write of segment 5
    for i in range(16):
        db.set("abcd"[i % 4], str(i % 10))
    db.set("z", "9")

    # Assert: 1+2 -> 1-2, 3+4 -> 3-4, then 1-2 + 3-4 -> 1-4
    assert segment_names(folder) == ["segment-000001-000004.log", "segment-000005.log"]


def test_merge_keeps_last_value_and_next_number(folder):
    # Arrange
    db = Database(folder, max_segment_size=16)
    for value in ["1", "2", "3", "4", "5", "6", "7", "8"]:
        db.set("a", value)

    # Act: segment 3 opens, so 1 and 2 are merged
    db.set("b", "9")

    # Assert
    assert segment_names(folder) == ["segment-000001-000002.log", "segment-000003.log"]
    f = open(os.path.join(folder, "segment-000001-000002.log"), encoding="utf-8")
    assert f.read() == "a,8\n"
    f.close()
    assert db.get("a") == "8"
    assert Database(folder, max_segment_size=16).list() == {"a": "8", "b": "9"}


def test_deleted_key_does_not_come_back(folder):
    # Arrange
    db = Database(folder, max_segment_size=16)
    db.set("a", "1")
    db.set("b", "2")
    db.set("c", "3")
    db.set("d", "4")
    db.delete("a")
    db.set("e", "5")
    db.set("f", "6")
    db.set("g", "7")

    # Act: merge and restart
    db.set("h", "8")
    db2 = Database(folder, max_segment_size=16)

    # Assert
    assert db2.get("a") is None


def test_tombstone_is_copied_if_merge_does_not_include_oldest(folder):
    # Arrange: "a" is in 1-2 and segment 3 deletes it
    write_file(folder, "segment-000001-000002.log", "a,1\n")
    write_file(folder, "segment-000003.log", "a,__DELETED__\n")
    write_file(folder, "segment-000004.log", "b,2\n")
    write_file(folder, "segment-000005.log", "")
    db = Database(folder, max_segment_size=16)

    # Act
    db.merge("segment-000003.log", "segment-000004.log", False)

    # Assert
    db2 = Database(folder, max_segment_size=16)
    assert db2.get("a") is None


def test_clean_folder_at_start(folder):
    # Arrange: the program stopped after step 2 of one merge and after
    # step 1 of another one
    write_file(folder, "segment-000001.log", "a,1\n")
    write_file(folder, "segment-000002.log", "a,2\n")
    write_file(folder, "segment-000001-000002.log", "a,2\n")
    write_file(folder, "segment-000003-000004.log.tmp", "b,3\n")
    write_file(folder, "segment-000003.log", "b,3\n")

    # Act
    db = Database(folder, max_segment_size=16)

    # Assert
    assert segment_names(folder) == ["segment-000001-000002.log", "segment-000003.log"]
    assert db.list() == {"a": "2", "b": "3"}
