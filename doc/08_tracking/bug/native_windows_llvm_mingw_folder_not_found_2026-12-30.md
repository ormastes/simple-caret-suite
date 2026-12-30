# Windows: the compiler does not find llvm-mingw in ~/.simple/toolchains

- Compiler: 1.0.0-rc.86 windows-x86_64, GitHub runner windows-2025.
- Seen in: Stop control run 52653199692, job 162943222906.

`~/.simple/toolchains/llvm-mingw-20260922-ucrt-x86_64/bin/clang.exe` exists, as the
install step tests. After all 692 modules were compiled, the link ended with:

    [cc-detect] error: only MSVC-flavoured LLVM found (C:/Program Files/LLVM/bin/clang.exe)

Likely cause, not proven on the runner: `_windows_home_llvm_mingw_dirs`
(`src/compiler/70.backend/backend/runtime_compiler.spl`) lists the folder with
`cmd.exe /c dir /b /ad "<folder>" 2>nul` as one argument. When a program start escapes
the inner quotes as `\"`, `cmd.exe` does not understand them: from Python the same
command ends with 1 and lists nothing, and without the quotes it lists the folder.
The function then returns no folder and says nothing.

The workflow sets `SIMPLE_LLVM_MINGW_ROOT`, which is read without a listing, as the
workflows of the Simple repository do. It links a small program first, so a fault of
this kind shows before the long build.
