# A line that starts with `(` after a block-form `val x = if` breaks the native build

- **Id:** native_block_if_value_followed_by_tuple_line_2026-12-30
- **Severity:** P2
- **Status:** open, in the compiler (ormastes/simple)

## Symptom

rc.87 and rc.89 refuse `src/lib/nogc_async_mut/oauth2.spl`:

```
HIR lowering error in src/lib/nogc_async_mut/oauth2.spl: unresolved name: expires_at at src/lib/nogc_async_mut/oauth2.spl:83:17
```

The lines are

```simple
    val expires_at = if expires_in > 0 and expires_in <= OAUTH2_I64_MAX - now:
        now + expires_in
    elif expires_in > 0:
        OAUTH2_I64_MAX
    else:
        now + 3600

    (true, tok, expires_at)
```

The smallest program that fails (rc.89, Linux, `compile --format=native`):

```simple
fn f(e: i64, now: i64) -> (bool, i64):
    val at = if e > 0:
        now + e
    else:
        now + 3600
    (true, at)
```

It builds and gives the right value with `return (true, at)`, with `match`
instead of `if`, or when a `var` is assigned in a plain `if`. So the line that
starts with `(` is probably read as a continuation of the `if` value.

## Effect here

`src/app/devhub/main.spl` imports this module through `adapter_outlook`, so the
DevHub program and the specs that import its mail commands do not build either.
`test/01_unit/app/devhub/adapter_outlook_spec.spl` and
`test/01_unit/app/devhub/oauth_form_encoding_spec.spl` are listed in
`test/specs_not_in_ci.txt`.
