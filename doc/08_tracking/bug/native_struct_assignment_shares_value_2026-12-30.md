# Assigning a struct shares it instead of copying it

- **Id:** native_struct_assignment_shares_value_2026-12-30
- **Severity:** P1: changes another value without any message
- **Status:** open, in the compiler (ormastes/simple)

A `struct` is a value: a copy must not change with the original. rc.89 (Linux,
`compile --format=native`) copies in `var c = a`, but not in the cases below.
Each line names the right value.

```simple
struct In:
    a: text
struct P:
    id: text
    n: i64
    sub: In
class C:
    id: text

fn say(what: text, got: text, right: text):
    val mark = if got == right: "ok   " else: "WRONG"
    print("{mark} {what}: got {got}, right {right}")

fn make() -> P:
    P(id: "one", n: 1, sub: In(a: "x"))

fn by_value(p: P):
    var q = p
    q.id = "two"

fn by_mut(mut p: P):
    p.id = "two"

fn main() -> i64:
    val a = make()
    var c = a
    c.id = "two"
    say("var c = a; c.id = ..", a.id, "one")

    val b = make()
    var d = b
    d.sub.a = "y"
    say("var d = b; d.sub.a = ..", b.sub.a, "x")

    val e = make()
    var f = e
    f = e
    f.id = "two"
    say("f = e; f.id = ..", e.id, "one")

    val g = make()
    var h = P(id: "o", n: 2, sub: In(a: "o"))
    h = g
    h.sub.a = "y"
    say("h = g; h.sub.a = ..", g.sub.a, "x")

    val i = make()
    by_value(i)
    say("function copies its parameter", i.id, "one")

    var j = make()
    by_mut(j)
    say("mut parameter", j.id, "two")

    val k = make()
    var l = k.sub
    l.a = "y"
    say("var l = k.sub; l.a = ..", k.sub.a, "x")

    val inner = In(a: "x")
    var m = make()
    m.sub = inner
    m.sub.a = "y"
    say("m.sub = inner; m.sub.a = ..", inner.a, "x")

    val part = In(a: "x")
    var built = P(id: "p", n: 1, sub: part)
    built.sub.a = "y"
    say("P(sub: part); built.sub.a = ..", part.a, "x")

    var list = [make()]
    var n = list[0]
    n.id = "two"
    say("var n = list[0]; n.id = ..", list[0].id, "one")

    n = list[0]
    n.id = "three"
    say("n = list[0]; n.id = ..", list[0].id, "one")

    val q = make()
    var field = [q]
    field[0].id = "two"
    say("[q]; field[0].id = ..", q.id, "one")

    val o = make()
    var pushed: [P] = []
    pushed.push(o)
    pushed[0].id = "two"
    say("push(o); pushed[0].id = ..", o.id, "one")

    var cls = [C(id: "one")]
    val shared = cls[0]
    cls[0].id = "two"
    say("class from an array is shared", shared.id, "two")

    val r = C(id: "one")
    var s = r
    s = r
    s.id = "two"
    say("class is shared", r.id, "two")
    0
```

Wrong in native code: `f = e` to an existing `var` (also for a nested struct),
`m.sub = inner`, `var n = list[0]`, `n = list[0]`, `[q]` and `push(o)`. Right:
`var c = a`, `var l = k.sub`, a constructor argument, a parameter, a `mut`
parameter, and a `class`, which is shared.

The interpreter (Rust seed) is right in all but one: `[q]` shares there too.

## Effect here

`changed = plan` followed by a change of `changed` also changes `plan`. In the
group orchestrator-1 this fails `container_execution_v2_spec:105` and `:108`,
`agent_preflight_binding_v1_spec:90` and `container_service_user_v2_spec:74`.

Specs of the groups orchestrator-1 and orchestrator-2 (CI run 52748164143) change such copies too. For
`placement_spec` and `host_signed_prepare_spec` a small program showed that this is the cause; for the
others it is likely, not shown. The small program built with rc.87
(Linux aarch64) also shares a list inside a copied struct (`var c = a; c.sub.list[0] = ..`) and a
struct from `.unwrap()` (`val x = made().unwrap(); var w = x; w.id = ..`).

- `placement_spec`, `host_signed_prepare_spec`, `host_primary_attach_record_v1_spec` and
  `windows_simple_container_adapter_recovery_v2_spec` make a new value for each case now and
  expect the same as before. CI has not run them yet.
- Group orchestrator-1 of the same run: `container_primary_attach_v1_spec`,
  `container_terminal_session_v1_spec`, `controller_container_dispatch_v2_spec`,
  `controller_parent_budget_spec` and `controller_workload_fence_spec` do the same.
- `host_prepare_replay_spec` runs in CI and may fail for this until the compiler is a later one: the copies are in its fixture, which is in ormastes/simple.

ormastes/simple commit f31da591256 copies most of the forms. rc.87 does not contain it, rc.90 does.
