# A text with `{name="value"}` does not compile

- Compiler: 1.0.0-rc.89 linux-x86_64, `simple compile --format=native`.
- Seen in: `test/02_integration/app/scv_parser_integrity_spec.spl`, an awk program in a text.

    fn main() -> i64:
        print "a {OFS=\"|\"} b"
        0

Expected: the text as written, as for `{print $2}` and `{$3=\"sha\"; print}`, which are
no Simple expressions and compile; or an error that names the text and its line.
Actual: `HIR lowering error in e.spl: unsupported expression kind`, without a line.

The spec now gives awk the separator with `-v 'OFS=|'`. `{{OFS=\"|\"}}` compiles too.
