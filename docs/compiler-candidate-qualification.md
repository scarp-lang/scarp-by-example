# Qualify a new Scarp release without migrating the course

A released compiler may change CLI behavior, diagnostics, or the semantics of
existing lessons. This three-platform workflow tests a published
candidate independently from the active numbered course pin and historical
workshops. It never deploys Pages, changes fixtures, publishes a release or
updates a compiler pin.

Pull requests targeting `main` that change qualification or course-verification
inputs automatically qualify the published **v0.0.8-alpha.1** release at
`1fb543716cdac3ecf99d271a071c3129cfc6ab86`. The workflow tests the PR merge
revision, not the moving compiler main branch. This is a candidate only: the
active numbered-course pin is unchanged. Update the explicit PR candidate in a
reviewed change when a newer published release is selected. Manual dispatch
continues to require an explicit version and commit.

1. For a manual run, confirm the release exists and obtain its exact peeled tag commit.
   In GitHub Actions, open **Qualify a published compiler candidate**, choose
   **Run workflow**, and supply the version without `v` and the full 40-character
   commit. The workflow checks published metadata and the remote tag before
   building from that SHA. A tag without a published release is insufficient.
2. The workflow builds the exact checkout using `cargo build --locked --offline`.
   It verifies the checkout is clean and the executable reports the requested
   version. It runs the existing numbered lessons, guided labs, CLI contract,
   declarative project and legacy-to-modern migration verifiers separately.
3. Download the JSON reports from the Linux, Windows and macOS jobs. The report
   identifies the course commit, candidate version/commit, platform and each
   suite's exit status, bounded output excerpts and overall result. A failure or
   timeout in one suite does not prevent collecting the other outcomes.
4. Resolve any failures before migrating. In particular, the existing CLI
   verifier intentionally rejects unreviewed scaffold versions. A failure there
   means the scaffold contract needs review; never change the version allowlist
   merely to get a green check. Compare the actual new compiler behavior first.
5. Only after all three platforms pass, propose a separate course-pin migration
   and rerun the full existing CI and historical workshop checks on its exact PR
   head. This workflow does not certify release binaries, all historical
   workshop behavior under the new compiler, or native/browser compatibility.

## Local use

From the course checkout (after committing the qualification files):

```sh
python scripts/qualify_compiler_candidate.py --version VERSION --commit SHA \
  --compiler-source /path/to/scarp --compiler /path/to/scarp/target/debug/scarp \
  --report /path/to/new-candidate-report.json
```

Use `scarp.exe` on Windows. Replace VERSION and SHA with the exact release
identity. Build the compiler first; the script checks source and binary version,
not the cryptographic provenance of an arbitrary executable. Add
`--check-publication` to check the live release and tag using authenticated `gh`
and Git. Offline reports explicitly mark publication as unverified. The
compiler checkout must be clean (ignored build outputs are allowed), and the
course tracked files must be committed. Choose a new report filename each run.

The command returns 0 for all suites passing, 1 for suite failures, and 2 for
identity/setup errors. Reports only exist after a valid setup; a missing artifact
is not a passing result. Unit-test helpers with:

```sh
python -m unittest discover -s scripts -p test_qualify_compiler_candidate.py
```

## Consolidated evidence gate

The final **Require complete three-platform evidence** job runs after the entire
matrix, even if a platform fails. It downloads only artifacts from the current
workflow run **and attempt**, preserving each platform's own directory, and checks the report
schema, exact course commit, candidate tag identity, platform, publication
flag, complete ordered suite inventory, exit codes, and overall verdict.
The matrix job itself must also succeed. Missing, duplicated, malformed, stale,
unpublished, failed or contradictory reports block qualification. Review
`qualification-summary-ATTEMPT/candidate-summary.json` in the run artifacts; the
workflow must also be green. A successful report is compatibility evidence for
that exact revision, not a release approval, cryptographic build attestation or
automatic permission to modify course pins.

To review downloaded evidence locally, arrange each `candidate-report.json`
under `candidate-ATTEMPT-ubuntu-latest/`, `candidate-ATTEMPT-windows-latest/`, and
`candidate-ATTEMPT-macos-15/` in one directory, replacing ATTEMPT with the
recorded run attempt (for example `1`). Obtain the course commit and actual
matrix conclusion from that same workflow run. Then run:

```sh
python scripts/review_candidate_reports.py --reports /path/to/reports \
  --attempt ATTEMPT --course-commit COURSE_SHA --version VERSION --commit COMPILER_SHA \
  --matrix-result success --output candidate-summary.json
```

Use `success` only when the recorded matrix conclusion was successful. The
local command checks consistency; it cannot authenticate downloaded files.
It exits 1 for blocked evidence or 2 for invalid arguments/output errors and
never overwrites an existing summary.

If retrying qualification, start a new workflow run or use **Re-run all jobs**.
Re-running only failed jobs can leave reports from successful platforms in the
previous attempt; this is deliberately blocked rather than mixing evidence.
