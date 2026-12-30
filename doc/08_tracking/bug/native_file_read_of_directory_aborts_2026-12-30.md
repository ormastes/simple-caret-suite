# A native program stops when it reads a directory as a file

- **Id:** native_file_read_of_directory_aborts_2026-12-30
- **Severity:** P2: a wrong path ends the program instead of giving an error
- **Status:** open; the fix for `src/runtime/runtime_native.c` is made in ormastes/simple, branch
  `work/r4-read-directory-20261230`

`file_read_bytes_result(<directory>)` in a native Linux build ends the program with
`panic: out of memory: array: 9223372036854775807 x 1 bytes`. Seen in CI with rc.87:
`dense_storage_file_negatives_spec.spl`, where the storage port must answer
`STORAGE_PORT_IO` for a directory.

Cause, read in the source: on Linux `fopen` opens a directory for reading, and `ftell` at
its end gives the largest 64-bit number. The function that reads a file's bytes takes it as
the size. `rt_file_read_lines` and the function after `ftello` in the same file do the same;
`runtime.c:1109` and `core_fs.spl:881` (`rt_file_size`) also use the value.
The fix belongs there: refuse what `fstat` does not call a regular file or a stream.

The one example that reads a directory is in `dense_storage_unreadable_path_spec.spl`,
which waits for the fix.
