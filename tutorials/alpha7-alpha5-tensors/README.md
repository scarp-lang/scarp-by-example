# Tensors, gradients, typed integers, and native entrypoints

**Optional workshop for the published Scarp v0.0.7-alpha.5 prerelease.**
[हिन्दी अध्ययन गाइड](../../docs/hi/alpha7-alpha5-tensors.md) ·
[Compiler release](https://github.com/scarp-lang/scarp/releases/tag/v0.0.7-alpha.5)

This workshop is pinned to the immutable source commit
`e36ad4164244742bdfea65465783e274686dacda`. It does **not** change the numbered course's
compiler target or assume unreleased features from the compiler's `main`.
All examples run locally; the website is not a browser-based Scarp interpreter.

## Run the exercises

Build the published commit or use its matching release executable, then run
these commands from the **repository root**:

```sh
scarp version
scarp verify tutorials/alpha7-alpha5-tensors/tensor_learning.srp
scarp exec tutorials/alpha7-alpha5-tensors/tensor_learning.srp
scarp exec tutorials/alpha7-alpha5-tensors/tensor_shapes.srp
scarp exec tutorials/alpha7-alpha5-tensors/integer_widths.srp
scarp exec tutorials/alpha7-alpha5-tensors/tensor_or_network.srp
```

| Program | Skill to practice | Check yourself |
| --- | --- | --- |
| [tensor_shapes](tensor_shapes.srp) | Rank-zero values, empty axes, transpose and broadcast | Why is an empty `2 × 0` tensor still able to sum along axis 1? |
| [tensor_learning](tensor_learning.srp) | Matmul, loss, reverse differentiation, SGD and scalar derivatives | Why is the weight gradient `[38.0, 54.0]`? |
| [tensor_or_network](tensor_or_network.srp) | Two-layer neural network, gradients and update loop | Why must all four gradients use the **same** forward-pass parameters? |
| [integer_widths](integer_widths.srp) | Explicit signed/unsigned conversions and bounded shifts | Why does an 8-bit left shift of 129 yield 2? |
| [lifetime_windows](lifetime_windows.srp) | Immutable views into float and integer arrays | What should happen to existing views after the original binding's last use? |
| [native_linux_exit](native_linux_exit.srp) | Pure entrypoint with bounded native execution | What exit status does sum of indices 0 through 9 return? |

Every interpreted lesson has a matching, exact, LF-terminated `.stdout` fixture.
**Predict the output before reading that file.** The first three interpreted
programs and the native entry source are unchanged files from the published
compiler repository; `tensor_shapes` and `integer_widths` are additional
teaching exercises based on its verified examples and specifications.

## Concepts and boundaries

- A `tensor<float, ...>` carries its **exact shape in its type**, not just a
  list of arbitrary values. Tensors are immutable and use finite binary64 cells.
  A shape can have zero cells. Rank and cell counts are resource-bounded.
- `matmul` contracts compatible axes; `tensor_broadcast` aligns trailing axes.
  Reshape and certain slices share cell storage without copying it.
- `tensor_value_grad(parameter, loss)` returns a `(loss, gradient)` tuple.
  Learn what is differentiated, what is held constant, and why the graph is
  deliberately bounded before treating gradients as a general autodiff system.
- `tensor_sgd`, `tensor_adam`, and `tensor_adamw` return **new** values;
  the source and its snapshots are unchanged. The OR network uses explicit
  backward helpers and SGD, not hidden automatic training.
- `i8`–`i128` and `u8`–`u128` are distinct from `integer`. Integer
  conversions are explicit; ordinary arithmetic checks range. Bit shifts
  discard bits outside a fixed width, and wrapping arithmetic is opt-in.
- `scarp native-exe` is a separate, **experimental Linux x86-64 scalar**
  backend. It cannot compile tensor programs, and a process status is not
  the same as stdout. No native support on macOS/Windows is implied.

## Guided investigation

1. Trace `features × weights` by hand. Calculate the total squared loss,
   then calculate each weight's derivative and compare it with the fixture.
2. In `tensor_shapes`, predict the shape *and* elements of each result before
   calling `scarp exec`. Change an extent and observe the shape diagnostic.
3. Change `flags` from `u8` to `u16` **and update the conversion**. Predict the
   new left-shift result. Experiment with `wrapping_add` versus checked `+`.
4. Trace one OR network training epoch. Identify the hidden-layer and
   output-layer gradients and explain what the final Boolean checks mean.
5. Explain why `window` and `ints_window` are safe snapshot-style views,
   without exposing explicit borrowing, reference counting, or a GC API.
6. On a Linux x86-64 runner, use `scarp native-exe linux-x86_64 1000 4096
   tutorials/alpha7-alpha5-tensors/native_linux_exit.srp -o scarp-exit`
   and check the **process exit status 45**, not a printed result.

## Validate against the exact compiler release

```sh
python -m unittest discover -s scripts -p 'test_alpha7_alpha5_tensors.py'
python scripts/verify_alpha7_alpha5_tensors.py \
  --compiler /absolute/path/to/scarp \
  --compiler-source /absolute/path/to/scarp-at-pinned-commit
```

The verifier checks release metadata, Git blob identities, compiler commit
and version, static checking, exact stdout, invalid-source diagnostics,
and (on Linux x86-64) a standalone native binary. GitHub Actions runs
the source build and tests on Linux, Windows and macOS. A passing static
check alone is not proof that an interpreted program prints the right value.

## Source attribution

The unchanged `tensor_learning`, `tensor_or_network`,
`lifetime_windows`, and `native_linux_exit` source programs and their
associated output fixtures are from
[scarp-lang/scarp](https://github.com/scarp-lang/scarp/tree/v0.0.7-alpha.5/examples),
pinned to the exact source identities recorded in `compiler-target.json`.
See the upstream repository's licensing and this repository's
[Apache-2.0 license](../../LICENSE-APACHE-2.0) and
[third-party notices](../../THIRD_PARTY_NOTICES.md).
