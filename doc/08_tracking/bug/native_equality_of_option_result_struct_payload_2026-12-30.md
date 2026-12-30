# `==` does not compare the payload of `Ok`, `Err`, `Some(struct)` and arrays of structs

- **Id:** native_equality_of_option_result_struct_payload_2026-12-30
- **Severity:** P1: a wrong result without any message
- **Status:** open, in the compiler (ormastes/simple)

rc.89 (Linux, `compile --format=native`) builds this program without a message.
Each line it prints names the right value; the interpreter gives `ok` for all.

```simple
struct In:
    a: text
struct Ba:
    id: text
    items: [text]
struct Deep:
    sub: In

fn say(what: text, got: bool, right: bool):
    val mark = if got == right: "ok   " else: "WRONG"
    print("{mark} {what}: got {got}, right {right}")

fn ba(k: i64) -> Ba:
    Ba(id: "b{k}", items: ["i{k}"])
fn err(k: i64) -> Result<i64, text>:
    Err("E{k}")
fn okk(k: i64) -> Result<text, text>:
    Ok("E{k}")
fn some(k: i64) -> text?:
    Some("E{k}")

fn main() -> i64:
    val one = 1
    val t = "b{one}"
    say("text", t == "b1", true)
    say("[text]", [t] == ["b1"], true)
    say("Some(text)", some(1) == Some("E1"), true)
    say("Err(text)", err(1) == Err("E1"), true)
    say("Err(text) !=", err(1) != Err("E1"), false)
    say("Err(text) other", err(1) == Err("E2"), false)
    say("Ok(text)", okk(1) == Ok("E1"), true)
    say("struct with text", In(a: t) == In(a: "b1"), true)
    say("struct with text, other", In(a: t) == In(a: "b2"), false)
    say("struct with struct", Deep(sub: In(a: t)) == Deep(sub: In(a: "b1")), true)
    say("struct with array", ba(1) == ba(1), true)
    say("Some(struct)", Some(In(a: t)) == Some(In(a: "b1")), true)
    say("[struct]", [In(a: t)] == [In(a: "b1")], true)
    var d: Dict<text, In> = {}
    d["k"] = In(a: t)
    say("dict.get(k) == Some(struct)", d.get("k") == Some(In(a: "b1")), true)
    0
```

Wrong in native code: `Err(text) ==` and `!=`, `Ok(text)`, `Some(struct)`,
`[struct]`, `dict.get(k) == Some(struct)`. Right: text, `[text]`,
`Some(text)`, and a struct compared directly. `Err("E1")` is equal only when
both sides are the same literal.

## Effect here

- `scv_db_bridge_store_it_spec`: 14 of 28 checks fail, lines 71 to 107.
- `host_identity_encode_wipe_v1_spec:88`, `host_identity_sign_v1_spec:40`,
  `container_exec_v3_spec:69`, `container_workspace_preparation_v3_spec:71`.
- About 560 checks in 50 specs compare with `Ok(..)`, `Err(..)` or `Some(..)`.
- Product, repaired here on 2026-12-30: `checkpoint_store.spl` and `checkpoint_validation.spl`
  compared `accepted.get(id) != Some(batch)`, so a compiled SCV could refuse a valid checkpoint
  with `SCVDB_CHECKPOINT_ACCEPTED_REGRESSION`; `remote_run_frames_v1.spl` compared with `Ok(..)`,
  so a compiled controller could not recognise a reaped remote run. They compare after unwrap now.
- Product, in the library of ormastes/simple (`src/compiler/80.driver/scv/`): `store.spl:699`,
  `restore_mutation_owner_v1.spl:229`, `maintenance.spl:130`, `native_shadow.spl:183`,
  `shadow.spl:47,66,79`, `integrity.spl:55,636,771`, `stabilize.spl:122`, `integrity_checkpoint.spl:31` and `parser_lock.spl:76` compare
  `scv_content_id_for_file(path)` with `Ok(id)`.
  Measured with rc.87: the id of one file, taken twice, is unequal to `Ok(id)` and equal after
  unwrap. So a compiled SCV restores no file: `ERROR corrupt chunk: sha256_...`. That is
  `scv_structural_storage_v1_spec:86`, still red until the library or the compiler is repaired.
- Also wrong with rc.87: `Some(8765) == port` for an `i64?` (repaired in `ide.spl`), and an enum
  payload that holds a list of structs, directly or in a struct (`DbOperation.Create`,
  `UpdateFields`, `Tombstone`, `AppendObservation`). `Some(text)` is right.
  Comparing those payloads one by one, bound by `match`, is wrong too; which part differs is not
  known.
  Two checks of `simple_distributed_textual_databases_spec` stay red for it: the decoded patch
  and the decoded operations. The decoded patch encodes to the same bytes.
- `simple_distributed_textual_databases_spec` (group scv-4): 34 checks. It compares the text of
  `.unwrap()` and `.unwrap_err()` now.
- **SCV cannot read back what it stored.** Built with rc.87, restore, `export-manifest` and `fsck`
  answer `corrupt chunk` for every file: the library compares `scv_content_id_for_file(path)` with
  `Ok(chunk)` in 13 places of `src/compiler/80.driver/scv`. The stored content is right (measured with
  library `da5dcbb` on Linux x86_64). So nothing may be released with rc.87.
