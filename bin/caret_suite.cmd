@echo off
rem caret_suite - unified Caret Suite workbench (Windows).
rem Prefers a cached native caret_suite.exe or cs.exe binary; falls back to simple.cmd.
if defined SIMPLE_CARET_SUITE_NATIVE (
    if exist "%SIMPLE_CARET_SUITE_NATIVE%" (
        "%SIMPLE_CARET_SUITE_NATIVE%" %*
        exit /b
    )
)
if defined SIMPLE_CS_NATIVE (
    if exist "%SIMPLE_CS_NATIVE%" (
        "%SIMPLE_CS_NATIVE%" %*
        exit /b
    )
)
rem The name release.yml packs, beside this file.
if exist "%~dp0simple-caret-studio.exe" (
    "%~dp0simple-caret-studio.exe" %*
    exit /b
)
if exist "%~dp0..\build\bootstrap\caret-package\caret_suite.exe" (
    "%~dp0..\build\bootstrap\caret-package\caret_suite.exe" %*
    exit /b
)
if exist "%~dp0..\build\bootstrap\caret-package\cs.exe" (
    "%~dp0..\build\bootstrap\caret-package\cs.exe" %*
    exit /b
)
if exist "%~dp0release\x86_64-pc-windows-msvc\caret_suite.exe" (
    "%~dp0release\x86_64-pc-windows-msvc\caret_suite.exe" %*
    exit /b
)
if exist "%~dp0release\x86_64-pc-windows-msvc\cs.exe" (
    "%~dp0release\x86_64-pc-windows-msvc\cs.exe" %*
    exit /b
)
if exist "%~dp0release\x86_64-pc-windows-gnu\caret_suite.exe" (
    "%~dp0release\x86_64-pc-windows-gnu\caret_suite.exe" %*
    exit /b
)
if exist "%~dp0release\x86_64-pc-windows-gnu\cs.exe" (
    "%~dp0release\x86_64-pc-windows-gnu\cs.exe" %*
    exit /b
)
if exist "%~dp0simple.cmd" goto source
>&2 echo error: no native Caret Suite program; build it in the folder above bin with: simple native-build src/app/llm_caret/cs_main.spl -o build/bootstrap/caret-package/caret_suite.exe
exit /b 127
:source
call "%~dp0simple.cmd" "%~dp0..\src\app\llm_caret\cs_main.spl" %*
exit /b %ERRORLEVEL%
