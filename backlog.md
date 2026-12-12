# Product Backlog

This document has the requirements of our key-value database. In phase 1 they came from the client feedback and the tests. For phase 2 we wrote them as user stories with acceptance criteria and we sorted them with MoSCoW.

## Phase 1 (done)

### Requirement 1: Input Validation (Issue #23)
Description: The system must validate database keys and values before doing anything.

Requirements:
* Invalid keys or values must raise a `ValueError`.
* The `set()` and `delete()` methods must reject invalid input.
* The system must not silently reject invalid operations.
* Client applications must be able to detect errors through exceptions.

### Requirement 2: Documentation Consistency (Issue #24)
Description: The README must match what the database really does.

Requirements:
* All documented methods must exist in the implementation.
* The methods `rebuild_index()` and `get_linear()` must be implemented if they are part of the API.
* The `delete()` method must follow the documented deletion behaviour.
* Documentation must be updated whenever the implementation changes.

### Requirement 3: Whitespace Preservation in Keys (Issue #25)
Description: The database must keep the exact keys that the user gives.

Requirements:
* Leading and trailing spaces must be preserved.
* Keys must not be stripped or changed.
* `" a"` and `"a"` must be different keys.
* The `set()`, `get()` and `delete()` methods must handle spaces in the same way.

| Issue | Requirement |
|-------|-------------|
| #23 | Input validation |
| #24 | Documentation consistency |
| #25 | Whitespace preservation |

## Phase 2 (segments and merge)

The idea of phase 2 is that the file cannot grow forever. When a file gets too big we close it and start a new one (a "segment"). Later we merge the closed segments to throw away old values. The rest of the database has to keep working like before.

Some words we use:
* **Active segment**: the only segment where we write.
* **Closed segment**: a full segment. It never changes.
* **Generation**: how many times the data of a segment was merged. A new closed segment is generation 0.

### Sprint goal

> At the end of the sprint, the database closes full segments, `get` finds keys across segments, `rebuild_index()` recovers state in order, closed segments merge safely following the generation rule, and the 32 tests from E1 plus the new segment/merge tests pass.

### Must have

**US1. Maximum segment size in the README** (1pt)
As a team member, I want the maximum size of a segment written in the README, so that it is a requirement and not something hidden in the code.
* The README says the unit (bytes) and the number.
* The README says what happens when a write does not fit.
* The README says that a line break is 1 byte because we open the files with `newline="\n"` (in Windows it would be 2 bytes otherwise).

**US2. Close the segment when it is full** (3pts)
As a user, I want the database to start a new file when the current one is full, so that files do not grow forever.
* If the segment is at the maximum size, `set` and `delete` write in a new segment.
* A closed segment is never written again.
* Segments have names with a number, for example `segment-000001.log` and `segment-000002.log`.
* A segment is never renamed, because the index uses the name.

**US3. `get` works in closed segments** (3pts)
As a user, I want `get` to find values in old segments, so that I do not lose data when a segment closes.
* `self.index` saves the segment and the position of each key.
* `get` looks in the index once and jumps to that position, it does not read the whole file.
* `get` of a key that does not exist still returns `None`.

**US4. Rebuild the index in order** (5pts)
As a user, I want `rebuild_index()` to read the segments from the oldest to the newest, so that the last line of a key still wins after restarting.
* If a key is in segment 1 and again in segment 3, we get the value from segment 3.
* A tombstone in a newer segment hides the value in an older one.
* `test_value_with_comma_survives_restart` still passes.

**US5. `delete` and `list` with several segments** (3pts)
As a user, I want `delete` and `list` to work with several segments, so that the API does not change.
* `list()` returns only the live keys of all the segments.
* `delete` of a key that does not exist writes nothing.

**US6. Tests from phase 1 stay green** (2pts)
As a team, we want the 32 tests from E1 to keep passing, so that we do not break what already worked.
* The 32 tests pass and none of them is edited or removed.
* The GitHub Actions workflow is green before we merge.
* The tests for issues #23, #24 and #25 are included.

**US7. Tests for the segments** (5pts)
As a team, we want tests (arrange, act, assert) for the segments, so that the new code is protected.
* There are tests for closing a segment, for `get` in a closed segment and for the ordered rebuild.
* Every bug we fix in this phase has a regression test. We write the test first and see it fail.
* The tests do not depend on an exact number of bytes without thinking about the line breaks.

**US9. Merge closed segments** (8pts)
As a user, I want to merge closed segments, so that the database uses less disk.
* We use the generation rule: if the two newest closed segments have the same generation, we merge them into one of the next generation.
* The merged segment is named with its range, for example `segment-000003-000004.log`.
* After a merge, `get` and `list` give the same results as before.
* The active segment is never merged.
* The merged data goes to a new file and the old files are not edited.
* We can check the result with the paper example from the slides (4 entries per segment).

**US11. Remove old segments after a merge** (3pts)
As a user, I want the old segments to be deleted after a merge, so that the disk really gets smaller.
* The merged segment is fully written before the old ones are deleted.
* The old segments are deleted only after the merged file has its final name.
* The index points to the merged segment after the merge.

**US13. Regression test for tombstones** (new) (3pts)
As a team, we want a test for deleted keys and merges, so that a deleted key does not come back.
* The test deletes a key, merges, restarts the database and checks that the key does not exist.
* We write the test first and see it fail before we fix the code.
* The test also checks that a tombstone is copied when the merge does not include the oldest segment.

### Should have

**US8. Merge rule in the README** (2pts)
As a team member, I want the merge rule written as a requirement, so that everybody knows what a merge keeps and what it drops.
* The README says that the merge keeps only the newest value of each key.
* The README explains the generations: if the two newest closed segments have the same generation, they are merged into one of the next generation.
* The README explains the range names, for example `segment-000003-000004.log`.
* The README says when a tombstone can be dropped: only if the merge includes the oldest segment. If not, the tombstone is copied to the result.



**US14. Team framework in the README** (new) (2pts)
As a team member, I want the README to say which framework we use and why, so that the choice is written down.
* The README answers the four questions: do the requirements change? how much does a mistake cost? how many teams are there? is there an external supervisor?
* The README says why we use Scrum (or the framework we choose) with those answers.
* The README says the Scrum roles for E2 (each person has a role that they did not have in E1).

**US15. Safe merge and cleanup at start** (new) (5pts)
As a user, I want the merge to be safe if the program stops in the middle, so that I do not lose data.
* Step 1: the result is written in a temporary file and saved with `os.fsync`.
* Step 2: `os.replace` gives the temporary file its range name.
* Step 3: the merged segments are deleted.
* Step 4: when the database starts, it deletes the temporary files and the segments that are already inside a range.
* There is a test that leaves a temporary file and an old segment and checks that they are cleaned at start.

**US10. Segment size as a parameter** (2pts)
As a developer, I want to choose the maximum size when I create the `Database`, so that the tests can use very small segments.
* `Database(path, max_segment_size=...)` works and the default value is in the README.
* A test can make several segments with only a few writes.

### Could have

**US12. Number of segments** (1pt)
* There is a method or attribute that tells how many segments exist (useful for tests).

**US16. Sorted segments (optional)** (8pts)
As a team, we may want sorted segments with a table in memory and a sparse index.
* This changes the file format, so we decide it before we program the merge.
* If we do not have time, it stays out of E2.

### Won't have (this phase)
* Hint files or snapshots of the index.
* Several processes writing at the same time.
* Crash recovery with checksums.
* Merging in the background.
* Command line.
