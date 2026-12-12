# Global Carbon Project datasets

This feedstock builds two Bookshelf volumes from Global Carbon Project data:

- `gcp-fossil-co2` (`bookshelf.yaml`, `build.py`): national fossil CO2 emissions by fuel,
  in absolute terms and per capita.
- `gcb-global-budget` (`bookshelf-gcb-global-budget.yaml`, `build-gcb-global-budget.py`):
  the Global Carbon Budget's yearly global sources and sinks.

This repository is a feedstock that turns upstream data into books on the
[Bookshelf](https://github.com/climate-resource/bookshelf).
`bookshelf.yaml` is the recipe and `build.py` builds one version of it.

<<<<<<< before updating
The two key files for a bookshelf feedstock are:

- `bookshelf.yaml` is the recipe declaring the metadata, versions and required versions.
- `build.py` is the script to process a given version of a dataset into data ready for the bookshelf.

## Getting started

Install the local virtual environment:

```bash
   make virtual-environment
```

Then build one version of the dataset:

```bash
   make run VERSION=2026v11
```

`VERSION` picks one entry from `books:` in the recipe.
The result lands in `bundle/2026v11` and is then validated.
`make run` builds `bookshelf.yaml` only, so build the other recipe directly:

```bash
   uv run bookshelf record --force --recipe bookshelf-gcb-global-budget.yaml --book 2026_v0.1 --bundle bundle/gcb-global-budget/2026_v0.1
   uv run bookshelf validate bundle/gcb-global-budget/2026_v0.1
```

This does not upload the result, but can be inspected locally.

## Publishing

Each pull request builds a preview for each version declared in `bookshelf.yaml`.
A URL to review the diff between the published versions and the built version are commented to the pull request.
Merging publishes that preview to the bookshelf.

If the recipe names a `bookshelf://` input that only the organisation can read,
CI resolves it with the workflow's own GitHub Actions token rather than a stored secret.
That needs the Bookshelf GitHub App installed on this repository,
otherwise the build works locally but every record job fails in CI.

Everything else about this feedstock lives in the README of
[copier-bookshelf-dataset](https://github.com/climate-resource/copier-bookshelf-dataset).
=======
Building, previewing and publishing are documented in
[copier-bookshelf-dataset](https://github.com/climate-resource/copier-bookshelf-dataset#working-on-a-feedstock).
>>>>>>> after updating
