# Follow a nested import diagnostic

This optional workshop uses the source-path diagnostic behavior from
Scarp compiler change [#474](https://github.com/scarp-lang/scarp/pull/474).
It does not change the compiler pinned for the course or require a published new version.

`main.srp` imports `modules/middle.srp`, which imports `value.srp` relative to
its own directory. A healthy copy prints `42`:

```console
scarp check tutorials/nested-import-diagnostics/main.srp
scarp exec tutorials/nested-import-diagnostics/main.srp
```

Copy the workshop to a throwaway directory and rename `modules/value.srp`
to `modules/value.disabled` in that copy. Run the same commands against the
copy. Both fail with `E0038`, and even `exec` prints no program output.
Start at the primary location in `middle.srp`: that import needs repair.
Follow the “imported from here” note to `main.srp` to understand how the
compiler reached that module. Restore the helper's original name and rerun.

Tools that consume `--diagnostic-format=json` should use `primary.path` for
the repair location and `related[].location` for context. Do not assume the
entrypoint is the file with the error, or parse platform-specific absolute
paths out of the human-readable error message.

The optional smoke check uses an explicit binary and makes all changes in a
temporary copy:

```console
python scripts/verify_nested_import_diagnostics.py --compiler /absolute/path/to/scarp
```
