# An `any?` value passed to an `any` parameter crashes when `.0` is read

- **Id:** native_optional_any_passed_as_any_crashes_2026-12-30
- **Severity:** P0: exit 139; every value of `std.json` is such a value
- **Status:** open in the compiler (ormastes/simple); `server.spl` avoids it

rc.89 and rc.87 (Linux, `compile --format=native`) build this without a message:

```simple
fn kind_of(value: any) -> text:
    if value == nil:
        return "null"
    val part = value.0
    if part == nil:
        return "null"
    part
fn mk(s: text):
    ("string", s)
fn mk_opt(s: text) -> any?:
    if s != "":
        return mk(s)
    nil
fn main() -> i64:
    eprint "got {kind_of(mk_opt("x"))}"
    0
```

It ends with SIGSEGV; right is `got string`. `kind_of` is `json_get_type` of `std.json`.

| Form | rc.89 | rc.87 |
|---|---|---|
| tuple literal, function without a result type, function `-> any` | right | right |
| `any?` from a function, pair, dict or list, also when it is `nil` or `None` | 139 | 139 |
| the same bound to `val v: any = ..` first | 139 | 139 |
| `.unwrap()` or `?? default` first | 139 | right |
| `if val v = opt:` or `match` first | right | right |

## Effect here

Seen in CI run 52690110089, job 163109612577: `image_message_type_checks_spec` stopped in
its first example. The proxy (`simple-caret`) reads the messages of every chat request
with these functions, also of requests without an image.

`src/app/llm_caret/server.spl` now takes each value out with `if val` first. Its spec, with
seven new examples for malformed requests, passes natively with rc.87 (13 examples, 153
checks). With rc.89 only the helper functions were tried: they are right, but
`json_serialize` still crashes, because the library itself uses `.unwrap()`. The proxy
calls it when it converts the image parts of a request.

A released proxy was not tried.

The rest of this repository reads JSON with `std.common.json.value`, which has a type.
Three SCV files use `json_parse_with_error` or `json_parse_strict_with_error` and
`json_get_type`: `github_issue_bridge.spl`, `github_provider.spl` and
`receipt_protection.spl` in `src/app/scv/db`. A native program with their functions does
not crash with rc.87; it does with rc.89. It showed another fault, in reading numbers: see
native_float_from_any_tuple_is_misread_2026-12-30.md.
