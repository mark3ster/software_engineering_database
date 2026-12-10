# Contributing

## GitHub Flow

Main always works. Every change goes into a new branch with its pull request.

## Why GitHub Flow fits Scrum

Short sprints, requirements change and a broken commit blocks everybody.

## Branches

Every branch is named `type/name/description`.

Example: `refactor/andrea/parse-line`

The types we use are `fix`, `feat`, `test`, `docs`, `chore` and `refactor`.

## Commits

Every commit message is `type: description`.

Example: `fix: discard a half-written line`

## Pull requests

- Nobody pushes directly to `main`.
- Every change goes through a pull request.
- The CI must be green (ruff and pytest).
- Another person reviews the pull request. You do not merge your own.
- Who reviews who: Marcos reviews Lucas, Lucas reviews Marcos, Andrea reviews Daniel and Daniel reviews Andrea.

## Run it on your computer

Before you push, run these three commands:

```
pip install -r requirements.txt
ruff check .
python -m pytest
```

## Defects

Every defect in phase 2 is an issue with the labels `defect` and `phase-2`.

## Releases

release-please opens the release pull request. Merge it with "Create a merge commit". Do not use squash.
