# Contributing

## GitHub Flow

Main always works. Every change goes into a new branch with its pull request.

## Why GitHub Flow fits Scrum

Short sprints, requirements change and a broken commit blocks everybody. Branches are short, so a change can be finished and reviewed inside the sprint. At the end of each sprint we tag a version.

## Branches

Every branch is named `type/name/description`.

Example: `refactor/andrea/parse-line`

The types we use are `fix`, `feat`, `test`, `docs`, `chore`, `refactor` and `ci`.

## Commits

Every commit message is `type: description`.

Example: `fix: discard a half-written line`

## Pull requests

- Nobody pushes directly to `main`.
- Every change goes through a pull request.
- The CI must be green (ruff and pytest).
- Another person reviews the pull request. You do not merge your own.
- Everyone reviews pull requests, not only one assigned person.

## Review questions

The person who reviews a pull request answers these five questions:

1. Is the CI green?
2. Does the new code have tests (Arrange-Act-Assert)?
3. Do the commits follow Conventional Commits?
4. Can you understand the change without asking the author?
5. Does the pull request only do what the title says?

If one answer is no, ask for changes and write which question it is.

## Run it on your computer

Before you push, run these three commands:

```
pip install -r requirements.txt
ruff check .
python -m pytest
```

## Defects

Every defect in phase 2 is an issue with the labels `defect` and `phase-2`.

A change in a requirement is an issue with the label `requirement-change`.

## Releases

release-please opens the release pull request. Merge it with "Create a merge commit". Do not use squash.
