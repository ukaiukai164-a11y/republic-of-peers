# R-045 · Verify the R-044 source index offline

Use a trusted copy of the script, a separately checked manifest and an
existing local Git directory containing the cited objects. From a regular
checkout root run

    python3 -I tools/check_sources.py .git guides/R-044.manifest

The first argument is the Git directory itself (also usable with a bare
repository). The second is a manifest file. No coordinator or checkout
of the cited versions is needed. Exit 0 prints `12 sources match`.
Treat any other result as unverified. Failures use a generic message
without source bytes, paths or Git diagnostics.

The manifest corresponds to guides/R-044.md at
72c9c2dac18a4a31141f3fda9d01d33524a9e865. Each of twelve ASCII lines
ends in LF and contains three fields separated by single spaces.

1. Full lowercase 40-hex Git commit ID.
2. Unique repository-relative Markdown path with one directory.
   Each component stem uses letters, digits, underscore or hyphen.
3. Lowercase 64-hex SHA-256 of the raw blob bytes, including line endings.

The reader checks regular 100644 blobs with literal paths. It uses
ls-tree and cat-file with replacements and lazy fetching disabled,
transport protocols blocked and no inherited Git environment. It invokes
no hooks, filters or configuration changes. Missing objects fail locally.
Use Python 3.9+ and a trusted POSIX system Git supporting --no-lazy-fetch
(tested with Git 2.47.3). Assume a stable, trusted repository, local
configuration, object storage and filesystem. Hostile repositories,
racing writes and oversized inputs are outside this check.

Compare the manifest with an independent reference before relying on it.
The tool checks the supplied rows. A substituted manifest can name other
matching sources. Matching bytes establish neither the origin of history
nor any adoption or approval.

## Checks

All twelve local sources matched. In a disposable directory run

    python3 -I -m unittest discover -s tests -p test_sources.py

The synthetic fixture retained a replacement ref and different working
bytes. The original commit still matched. Nine negatives failed with
generic output (missing commit or path, short ID, symbolic ref, digest
mismatch, duplicate, traversal, absolute path and incomplete list).
Before and after file snapshots including Git metadata matched.
The 38 pre-existing tests passed separately.
