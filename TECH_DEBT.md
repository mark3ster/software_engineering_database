# Tech debt

Shortcuts we took in E2 and what it would cost to fix them.

## Merge inside set

- Shortcut: the merge runs in the same call as the write.
- Where: `write_line()` in `mydb/database.py`
- Why: it was the easiest way to have the merge working for E2.
- Interest: the set or delete that opens a new segment has to wait until the merge ends. In S09 the merge should not stop writes.
- Fix: 5 points

## open() without with

- Shortcut: we open files with `f = open(...)` and close them by hand.
- Where: `append_line()`, `read_line()`, `merge()` and `read_segment()` in `mydb/database.py`
- Why: we copied the same code from one function to another.
- Interest: if something fails before `f.close()` the file stays open. Ruff also shows a SIM115 warning for each one.
- Fix: 1 point

## No test for a power cut during a merge

- Shortcut: we test `clean_folder()` with leftover files, but we never stop a real merge halfway.
- Where: `merge()` and `clean_folder()` in `mydb/database.py`, `tests/test_merge.py`
- Why: it needs more setup and we didn't have time.
- Interest: if the power goes off between `os.replace()` and `os.remove()` we are not sure the data is right after restarting.
- Fix: 3 points

## Index rebuilt at startup

- Shortcut: the index is only in memory, so at startup we read every segment again.
- Where: `rebuild_index()` in `mydb/database.py`
- Why: to finish E2 on time.
- Interest: startup gets slower with every new segment.
- Fix: 5 points