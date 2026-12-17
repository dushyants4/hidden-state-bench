# Contributing

Contributions that make the benchmark more useful as a reference are welcome. Please open an issue before a pull
request, so that a change can be discussed first. The issue forms cover the common cases.

## Welcome

- **Bug reports** about the scorer, a dataset file, the manifest, the checksums or the documentation, through the bug
  form.
- **Requests for new settings,** through the setting-request form. A request names the factor that changes from the
  main set and the generator parameters: family, sizes, number of states, mean dwells, separation, noise scale,
  clipping and regime type, as listed in [docs/DATASETS.md](docs/DATASETS.md). The generating program is not part of
  this release, so the maintainer generates accepted settings and releases them in a MINOR version.
- **Baselines** that use open, general-purpose tools with pinned versions and seeds, scored under the [reporting
  protocol](docs/PROTOCOL.md).
- **Validation:** independent checks of the scorer, the stored oracle values or the checksums.
- **Result reports,** through the result-report form. A report is the submitter's own statement; it is not verified,
  and it is not a ranking.

## Not accepted into the repository

- **Outputs of any laboratory's code,** such as fitted models, labels or derived data produced by another group's
  software.
- **Real recordings of any kind.**
- **Code copied from other projects.** Recipes point to the user's own copy of a method instead.

The repository holds only synthetic data and its own scripts, so that its provenance and licences stay simple.

## How contributions are reviewed

A change is accepted when the self-tests pass, the checksums verify, no stored value changes outside a MAJOR version,
every number in the documentation is computed from the repository's files, and any result follows the reporting
protocol. The benchmark has one maintainer, and reviews happen on a best-effort basis.

Contributions are accepted under the repository's licences: the Apache License 2.0 for scripts, and CC BY 4.0 for
data, figures and text ([LICENSES.md](LICENSES.md)).

## Conduct

Be respectful and constructive in issues and pull requests; contributions that are not may be closed.
