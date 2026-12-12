# Database

Small key-value database in Python that stores everything in a plain text file. Project for the Software Engineering course.

## How it works

The file is append-only: every write adds a line at the end and old lines are never edited or removed. If a key appears more than once, the last line is the one that counts.

To avoid reading the whole file on every `get`, we keep an index in memory (a dict called `index`). It maps each key to the position of its last line in the file.

- `set` adds a line at the end of the file and saves its position in the index.
- `get` looks for the key in the index and goes directly to that line.
- `delete` adds a line `key,__DELETED__` and removes the key from the index.
- `list` returns all the keys with their value.
- `rebuild_index` reads the whole file once and builds the index again. It runs when we create a `Database`, as if the program was restarting. The last line of each key wins, and keys that end as deleted are skipped.

## File format

One line per write:

```
key,value
```

Example (the `theme` key was written twice and `language` was deleted):

```
theme,dark
language,English
theme,light
language,__DELETED__
Meeting: Monday,room 4
```

- The key cannot be empty or have commas or line breaks (the comma is the separator).
- The value cannot have line breaks, but commas are fine.
- The value `__DELETED__` is reserved, because it marks a deleted key.
- Colons are allowed in the key, for example `Meeting: Monday`.
- Spaces are kept, so `"  a"` and `"a"` are different keys.
- The file uses UTF-8, so `ñ`, `Привет` and 🎉 work.

If the program stops in the middle of a write, the last line has no line break. That line is removed when the database starts.

## Usage

The database is a class (`Database`) and everything is done with its methods.

```python
from mydb.database import Database

db = Database("data")   # a folder, the segments are saved inside
db.set("theme", "dark")
print(db.get("theme"))   # dark
print(db.list())         # {'theme': 'dark'}
db.delete("theme")
print(db.get("theme"))   # None
```

`get` returns `None` if the key does not exist. `delete` does nothing in that case. `list` returns `{}` if the file does not exist or is empty. `set` and `delete` raise `ValueError` if the key or the value is not valid:

```python
db.set("Milk, bread", "buy today")   # ValueError, comma in the key
db.set("note", "line1\nline2")       # ValueError, line break in the value
db.set("a", "__DELETED__")           # ValueError, reserved value
```

There is a longer example in `main.py`.

## Tests

```
pip install -r requirements.txt
pytest
```

Every test uses its own temporary file, so they do not depend on each other. There are tests for `set`, `get`, `delete`, `list` and `rebuild_index`.

No commit should be pushed if a test fails. GitHub Actions runs the tests on every push.

## Limitations

- Old lines are only removed when two closed segments are merged, so the active segment can still have old values.
- All keys must fit in memory because of the index.
- When the program starts, `rebuild_index` reads the whole file, so it can be slow with a big file.
- If two `Database` objects use the same file, one does not see the changes of the other until we call `rebuild_index()`.
- Keys with commas and values with line breaks are not allowed.
- Not safe with several processes writing at the same time.
- There is no command line, it only works from Python.

## Requirements

Requirements from customer feedback are in the [Product Backlog](backlog.md).

### Maximum segment size

* The maximum size of a segment is **1048576 bytes (1 MiB)**.
* The size is measured in bytes, not in characters. We count the bytes of the UTF-8 text, so `ñ` is 2 bytes and 🎉 is 4 bytes.
* Files are opened with `newline="\n"`, so a line break is always 1 byte, also in Windows.
* If a write does not fit in the active segment, the segment is closed and the write goes to a new one.
* If one single line is bigger than the maximum, it goes alone in its own segment.
* The tests use a very small maximum size, so they do not need to write 1 MiB.

### Segments

* Only the active segment receives writes. A closed segment never changes.
* Names are `segment-000001.log`, `segment-000002.log`, and so on. A segment is never renamed, because the index uses its name.
* The index saves the segment and the position of the last line of each key.
* `rebuild_index` reads the segments from the oldest to the newest, so the last line of a key still wins.

### Merge rule

* Each closed segment has a generation. A segment that was just closed is generation 0.
* If the two newest closed segments have the same generation, they are merged into one segment of the next generation.
* The active segment is never merged.
* The merged segment keeps only the last line of each key.
* A merged segment is named with its range, for example `segment-000003-000004.log`.
* A tombstone (`key,__DELETED__`) can only be dropped if the merge includes the oldest segment. If not, the tombstone is copied to the result, because an older segment could still have that key and it would come back after a restart.
* The merge is done in 4 steps:
  1. Write the result in a temporary file and save it with `os.fsync`.
  2. Use `os.replace` to give it the range name.
  3. Delete the merged segments.
  4. When the database starts, delete the temporary files and the segments that are already inside a range.
* After a merge, `get` and `list` must give the same results as before.
* We do not save the generation: a segment of generation g has 2^g small segments inside, so we get it from the range in the name (`segment-000001-000004.log` has 4, so it is generation 2).

Example with 4 entries per segment (generation in brackets):

```
segment-000001.log (0)  +  segment-000002.log (0)   ->  segment-000001-000002.log (1)
segment-000003.log (0)  +  segment-000004.log (0)   ->  segment-000003-000004.log (1)
segment-000001-000002.log (1)  +  segment-000003-000004.log (1)  ->  segment-000001-000004.log (2)
```

## Why version 2.0.0

In version 1.0 the database was one file, and `Database` received the path of that file (`data.db` by default). Now it receives a folder (`data` by default) with the segment files inside. Code and data from 1.0 do not work without changes, so this is a major version.

## Team framework

We use **Scrum**, with short sprints. These are our answers to the four questions:

* **Do the requirements change?** Yes. The project grows in phases and each phase brings new requirements, so we need to plan again every sprint.
* **How much does a mistake cost?** Not much for the users, because it is a course project, but a broken commit stops the whole team. That is why no commit is pushed with failing tests.
* **How many teams are there?** One team of four people. We also review the work of another team, and they review ours.
* **Is there an external supervisor?** Yes, the professor checks the work in every delivery and gives us feedback.

Because the requirements change and we are only one small team, Scrum fits better than a plan that is fixed from the start. In every sprint we do a planning, a review and a retrospective. The Scrum roles (product owner, Scrum Master and developers) change in each delivery, and each person has a role that they did not have in E1.

### Roles in E2

* Product owner: Marcos Jiménez
* Scrum Master: Lucas Carvalho
* Developers: Daniel Cals and Andrea Ávila

## Points and velocity

We count one sprint per delivery. The velocity is the points we finished in that sprint. The details are at the end of [backlog.md](backlog.md).

| Delivery | Velocity |
|----------|----------|
| E1 (`v1.0`) | 17 pt |
| E2 (`v2.0.0`) | 45 pt |

E2 is still open, so we update this table after the sprint review on 15 Dec.

## Authors

- Daniel Cals
- Lucas Carvalho
- Andrea Ávila
- Marcos Jiménez