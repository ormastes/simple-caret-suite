# An array literal is empty when an element calls a function with an untyped parameter

- **Id:** native_array_literal_of_untyped_parameter_call_empty_2026-12-30
- **Severity:** P1: a wrong result without any message
- **Status:** not in rc.87, which CI uses; open in rc.89 (ormastes/simple)

rc.89 (Linux, `compile --format=native`) builds this program without a message:

```simple
fn mk(root, n: i64) -> i64:
    n + 1
fn main() -> i64:
    val a = [mk(1, 5), mk(1, 6)]
    print("{a.len()}")
    0
```

It prints `0`; right is `2`. `[7, mk(1, 5)]` is empty too, and so is
`val b: [i64] = [mk(1, 6)]`.

These are right: the same with `root: i64`; the call bound to a `val` first;
`a.push(mk(1, 5))`; a tuple with such a call.

## Effect here

`decode_integration_manifest` returned no agents, and `plugin_installer_spec`
failed at line 90 and stopped at line 91. The parameter of `_agent` in
`src/app/llm_caret/messaging/adapter/plugin/manifest.spl` now has its type. No
other array literal in `src` calls a function with an untyped parameter.

## Dictionaries and functions without a declared result

The same happens to a dictionary literal, and when the element calls a function
that declares no result type or `-> any`:

```simple
fn num(v: f64):
    ("number", v)
fn main() -> i64:
    val d = {"a": num(1.0)}
    val e = [num(1.0), num(2.0)]
    print("{d.len()} {e.len()}")
    0
```

It prints `-1 -1`; right is `1 2`. With `val n = num(1.0)` first, `{"a": n}` is
right. `json_number` and the other makers of `std.common.json.types` declare no
result type, so `json_object({"id": json_number(42)})` is `{}`. This fails
`github_issue_bridge_spec` with `GithubSchemaMismatch`: its fixture makes the
replies of GitHub that way. No literal in `src` does.
