# config_spec: `check(v)` fails in the converted spec, cause open

- Compiler: 1.0.0-rc.89 linux-x86_64.
- Seen in: CI run 52690110089, job 163109612577, `config_spec.spl`, 11 examples.
- Status: open.

Proven: in the converted spec, all 11 calls of

    fn check(v):
        native_check((v) == (true), "...")

    check(_test_parse_defaults())   # declared -> bool

fail. The examples of the same spec that compare the parsed values without this
function pass.

Not proven: that the missing parameter type is the cause. A program of its own with the
same function and call prints the right result with rc.89, rc.87 and the candidate of
2026-12-30.

The parameter is typed in the spec now (`v: bool`). Whether that is enough shows the next
CI run of llm_caret-2.
