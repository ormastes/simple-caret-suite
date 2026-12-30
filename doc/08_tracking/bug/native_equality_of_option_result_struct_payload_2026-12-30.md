# `==` of `Some`, `Ok`, `Err` and structs does not compare the payload

- **Id:** native_equality_of_option_result_struct_payload_2026-12-30
- **Severity:** P1: a wrong result without any message
- **Status:** open, in the compiler (ormastes/simple)

rc.89 (Linux, `compile --format=native`) builds this program without a message:

```simple
struct In:
    a: text
struct Ba:
    id: text
    items: [text]
fn ba(k: i64) -> Ba:
    Ba(id: "b{k}", items: ["i{k}"])
fn err(k: i64) -> Result<i64, text>:
    Err("E{k}")
fn main() -> i64:
    val one = 1
    val b1 = "b{one}"
    print(if err(1) == Err("E1"): "yes" else: "no")
    print(if Some(In(a: b1)) == Some(In(a: "b1")): "yes" else: "no")
    print(if [In(a: b1)] == [In(a: "b1")]: "yes" else: "no")
    print(if ba(1) == ba(1): "yes" else: "no")
    0
```

It prints `no` four times; right is `yes` four times. `Ok(text)` and
`dict.get(key) == Some(value)` are wrong in the same way. `Err("E1")` is equal
only when both sides are the same literal. Right are text, `[text]`,
`Some(text)`, and a struct of plain fields.

## Effect here

- `test/02_integration/app/scv_db_bridge_store_it_spec.spl`: 14 of 28 checks
  fail, lines 71 to 107, all comparisons with `Err(..)` or an array of structs.
- About 560 checks in 50 specs compare with `Ok(..)`, `Err(..)` or `Some(..)`.
- Product: `src/app/scv/db/checkpoint_store.spl:212` and `:256` and
  `src/app/scv/db/checkpoint_validation.spl:270` compare
  `accepted.get(id) != Some(batch)`. A compiled SCV can refuse a valid
  checkpoint with `SCVDB_CHECKPOINT_ACCEPTED_REGRESSION`.
