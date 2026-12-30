# `pass` as the only line of a function declared `-> ()` breaks the native build

- **Id:** native_pass_in_unit_function_typed_optional_2026-12-30
- **Severity:** P3
- **Status:** open, in the compiler (ormastes/simple)

rc.89 (Linux, `compile --format=native`) refuses

```simple
class C:
    n: i64
    me f(t: text) -> ():
        pass
```

with `optional value of type 'HirTypeKind::Optional(...)' cannot satisfy the
non-optional return type 'HirTypeKind::Unit' of function 'f'`. `pass_do_nothing`
fails in the same way. It builds without `-> ()`, or with `()` as the body.

Four methods here had this form (`yoga_layout/index.spl`, `InProcessTransport.spl`,
`SdkControlTransport.spl`); their body is now `()`, which means the same.
