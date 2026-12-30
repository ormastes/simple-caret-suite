# A field of an untyped lambda parameter is the first field

- **Id:** native_untyped_lambda_parameter_reads_first_field_2026-12-30
- **Severity:** P1: a wrong value without any message
- **Status:** open, in the compiler (ormastes/simple)

rc.89 (Linux, `compile --format=native`) builds this program without a message:

```simple
struct Pol:
    n: i64
struct Req:
    id: text
    n: i64
    selector: text
fn use_it(read: fn(Pol, Req) -> text):
    print(read(Pol(n: 1), Req(id: "a", n: 2, selector: "main")))
fn main() -> i64:
    val untyped = \_p, r: r.selector
    use_it(untyped)
    0
```

The value is that of `id`; right is `main`, which the interpreter gives. A
lambda `fn(_p: Pol, r: Req) -> text: r.selector` is right.

A second fault is near it: `rs.filter(\r: r.n == 2)` and `rs.any(..)` on an
array of structs end with SIGSEGV, with typed parameters too. `rs.map(..)` is right.

## Effect here

`gateway_publish_client_v2_spec` failed at lines 320 and 321: its reader returned
the wrong selector, and the gateway refused with `SCV_GH_PUBLISH_BASE_STALE`. In
the product the stage runner of `src/app/scv/gateway_ci_runner_v1.spl` could take
`limits.timeout_ms` for `limits.max_output_bytes`.

Both, and the lambdas of six other specs that read a later field, now declare
their parameter types. No other untyped lambda in `src` reads a field of a struct.
