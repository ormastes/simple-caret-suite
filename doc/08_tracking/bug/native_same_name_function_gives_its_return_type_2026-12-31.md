# Native: a function without a return type gets the type of a function with the same name

**Status:** open in the compiler; the library names the types since ormastes/simple b4235c33bb7
**Found:** CI run 52748164143, group `scv-1`: `gateway_github_v1_spec`, `github_provider_spec` and
`github_issue_bridge_spec` ended with SIGSEGV. Built alone, `github_provider_spec` passes.

`std.common.json.types` had `fn json_object(pairs: {text: any}):` without a return type, and the same
for `json_array`, `json_string`, `json_number` and `json_boolean`. `std.common.diagnostics.diagnostic_v1`
has `json_object`, `json_array` and `json_string` that return `text`. When both modules are in one
program, a caller of the first ones takes their value for a text, although it imports them by name.

```simple
use std.common.diagnostics.diagnostic_v1.{render_span_json}   # not used
use std.common.json.types.{json_object, json_number, json_string}
use std.common.json.serializer.{json_stringify}
fn made() -> any: json_object({"id": json_number(77.0), "name": json_string("x")})
fn main() -> i64:
    print json_stringify(made())
    0
```

| Compiler, library | With the unused import | Without |
|---|---|---|
| rc.87, library `da5dcbb` (Linux x86_64) | SIGSEGV | right |
| rc.87, the six functions with `-> any` | right | right |
| rc.90, library `da5dcbb` | does not build: `E-TYPE-FLOAT-TEXT` | not tried |

**Who is affected:** here only specs, whose fixtures build JSON with these functions. `llm_caret/main.spl`,
`llm_caret/cs_main.spl`, `orchestrator/main.spl` and `scv/main.spl` contain both modules too, but no source of
this repository calls the three functions. It is over for them when `SIMPLE_LIBRARY` has b4235c33bb7. Any
other function without a return type can still meet a namesake.
