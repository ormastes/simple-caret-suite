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

The tuple in the last line is apparently read as the arguments of a call of the
`if` value, so `expires_at` is used inside its own definition.

## Effect here

`test/01_unit/app/devhub/adapter_outlook_spec.spl` and
`test/01_unit/app/devhub/oauth_form_encoding_spec.spl` import this module and do
not build. They are listed in `test/specs_not_in_ci.txt`.
