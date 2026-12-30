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

Still wrong, because the fault is in the library: `json_serialize` writes `12` as
`4622945017495814144.0` (rc.87). The proxy uses it for the parts of a message with an
image, so a number inside such a part is sent on wrong. With the typed pair at lines 101
and 154 of `serializer.spl`, a trial copy of the library writes `42` for 42 (rc.87).
`json_to_number` in `types.spl` returns `any?` and stays wrong with the same change: that
needs the compiler.

These specs make replies with ids through `json_stringify`, so they are expected to fail
until the library or the compiler has the fix (not run yet with rc.87):
`github_issue_bridge_spec`, `github_provider_spec`, `gateway_github_v1_spec`,
`scv_db_github_binding_it_spec`, `scv_db_github_bridge_owner_it_spec` and
`scv_db_receipt_protection_it_spec`.
