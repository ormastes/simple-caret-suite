# An .spk with an unsafe entry name is refused with the wrong error code

- **Id:** spk_path_traversal_reported_as_invalid_zip_2026-12-30
- **Severity:** P3
- **Status:** open

## Symptom

`test/01_unit/app/dev_server/api_router_and_spk_package_spec.spl` fails at line
188 (`dotdot=SPK_PATH_TRAVERSAL`) and line 189 (`bs=SPK_PATH_TRAVERSAL`). For an
archive with the entry `../etc/passwd` or `bin\evil`, `inspect_spk_bytes_v1`
answers `SPK_INVALID_ZIP`. The archive is still refused.

## Cause

`zip_entries` in the standard library (`src/lib/nogc_sync_mut/archive/zip.spl`
on `release/1.0.0`) returns an empty list for an archive with an unsafe name.
`inspect_spk_bytes_v1` (`src/app/dev_server/spk_service_package_v1.spl:113`)
reads an empty list as "not a zip" and never reaches its own name check.

## Fix direction

The standard library should say why it returned nothing. Reading the archive a
second time here would add a second zip parser for untrusted input.
