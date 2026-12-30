# A float read from a tuple held in `any` is wrong in a native build

- **Id:** native_float_from_any_tuple_is_misread_2026-12-30
- **Severity:** P1: wrong values without a message
- **Status:** open in ormastes/simple (compiler, and `std.common.json` that uses it);
  the three SCV files here avoid it

```simple
fn wrap(v: f64):
    ("number", v)
fn read(object: any) -> f64:
    val number: f64 = object.1
    number
fn main() -> i64:
    eprint "{read(wrap(12.0))}"
    0
```

Built with `compile --format=native` on Linux, this prints 4622945017495814144.0 with rc.87
and rc.89 (the bits of 12.0 read as an integer) and 288230376151711744.0 with rc.90. With
the tuple in a dict it is 4622945017495814144.0 with rc.87 and rc.90, and SIGSEGV with
rc.89.

| Form (rc.87) | Result for 12.0 |
|---|---|
| `val n: f64 = o.1`, `o.1 as f64`, `val (k, n) = o`, returned directly, in a text | 4622945017495814144 |
| through a function `-> any?`, as `json_to_number` does | 577868127186976768 |
| `val pair: (text, f64) = o`, then `pair.1` | 12 |

Text, bool, list and object values read with `.1` were right.

## Effect here

`github_issue_bridge.spl`, `github_provider.spl` and `receipt_protection.spl` in
`src/app/scv/db` read ids this way: every valid id was refused as unsafe or as a wrong
schema. They now read the typed pair. A native program with the same functions and
`std.common.json` gives right results with rc.87 for whole, half, negative and largest
numbers.

`json_serialize` and `json_stringify` of the library read numbers this way too: with rc.87
`42` is written as `4631107791820423168.0`. The proxy uses `json_serialize` for the parts
of a message with an image, and the specs of the SCV bridge make replies with ids with
`json_stringify`. Until the library pin has a compiler with the fix,
`scripts/ci/complete_library.shs` puts the typed pair into lines 101 and 154 of
`serializer.spl`, for CI and releases; a trial with rc.87 then writes `42`.

`json_to_number` returns `any?` and stays wrong with a typed pair: 1 comes out as
575897802350002176 and is not equal to 1.0. That needs the compiler. Only one
example uses it here, no product file does. It was moved unchanged from `claude_cli_spec` to
`claude_cli_structured_output_spec`, which waits; move it back when the pin has the fix.
