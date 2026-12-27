# Design: Caret Suite (`cs`) Multi-Surface UI — TUI, Desktop GUI & Future Mobile GUI

- **Status:** Canonical Design (TUI & Desktop GUI active; Mobile GUI planned)
- **Date:** 2026-12-27
- **Architecture:** [`doc/04_architecture/caret_suite_mdsoc_plus_architecture.md`](../04_architecture/caret_suite_mdsoc_plus_architecture.md)
- **Login Contract:** [`doc/05_design/llm_login_manager.md`](llm_login_manager.md)

---

## 1. One Shared Core, Three Swappable Surfaces

Every `cs` surface is a thin view/input projection over **`30.app_core`**:
- **Screen table:** `caret_screen_sdn_v1()` and `caret_readonly_screen_sdn_v1()` in [`src/app/llm_caret/a2ui/cs_app_interface.spl`](../../src/app/llm_caret/a2ui/cs_app_interface.spl)
- **Authority policy:** `caret_authority_regions_sdn_v1()` (`workspace` -> `roster`, `detail`, `composer`), default-deny, `sendDataModel: false`
- **Commands & Queries:** `caret.refresh`, `caret.select`, `caret.send`, `/launch`, `/switch`, `/sub`, `/login`, `/mode`, `/server`
- **Shared state snapshot:** `CsDashboard` & `CsAgent` in [`src/app/llm_caret/cs_dashboard_model.spl`](../../src/app/llm_caret/cs_dashboard_model.spl)

No surface stores plaintext tokens, bypasses OAuth/MFA/WebAuthn consent, or duplicates business logic.

---

## 2. Launch-Mode × Surface Matrix

| Surface | Mode 1 (`direct_local`, default) | Mode 2 (`specified_server`, CS/SCV) | Mode 3 (`local_temp_daemon`) | Transport |
|---|---|---|---|---|
| **TUI** (`cs_dashboard.spl`) | Supported (local `smux`/`tmux`, zero daemon) | Supported (specified daemon + fail-closed `exit 4`) | Supported (hidden local temp `simple-cs-server`) | Local PTY / `pane_backend` + optional HTTP control |
| **Desktop GUI** (`cs_gui.spl`, `cs_gui_native_host.spl`) | Supported | Supported | Supported | Engine2D/Skia + HTML/A2UI + local/remote `cs_server` |
| **Mobile GUI — Future** (iOS/Android) | **Inapplicable** (no local PTY/tmux on phones) | **Required (TLS only)** | **Inapplicable** | A2UI over authenticated TLS `simple-cs-server` |

---

## 3. Surface 1 — Terminal UI (`TUI`, `40.surfaces.tui`)

Canonical implementation: [`src/app/llm_caret/cs_dashboard.spl`](../../src/app/llm_caret/cs_dashboard.spl) launched via [`src/app/llm_caret/cs_main.spl`](../../src/app/llm_caret/cs_main.spl) (`bin/cs`, `bin/caret_suite`).

- **Layout:** 2-column split at `>= 60` columns (`left 2/5` min 32 cols = `AGENTS` roster + `DETAIL` + `LOG`; `│` divider; `right 3/5` = live SGR-colored agent screen from `pane_backend`/`smux`). Supports `maximized` and `minimized` pane modes.
- **Navigation:** `Ctrl+G` leader (`n`/`p`, `1..9`, `r` restore), mouse click on roster/header buttons, bottom composer line (`> `).
- **Header:** Blue status bar showing session, mode, server status, and action buttons.

```text
+------------------------------------------------------------------------------+
| cs: caret  [M2:127.0.0.1:8317]  agents:2  [Max] [Min] [New]        12:04 UTC |
+------------------------------+-----------------------------------------------+
| AGENTS                       | AGENT  1: agy/personal (verified)             |
| > 1* agy/personal   running  | Antigravity CLI 1.6.4                         |
|   2  agy/work       pending  | ormastesqq@gmail.com (Google AI Ultra)        |
|                              |                                               |
| DETAIL                       | > hello                                       |
|   host: local  iso: worker   |   HELLO_FROM_CS_AGY                           |
|   quota: g-5h 55% / g-wk 82% |                                               |
| LOG                          |                                               |
|   ticket consumed once       |                                               |
+------------------------------+-----------------------------------------------+
| /launch <spec>  /switch <n>  /key <name>  /kill <n>  /quit  ·  Enter send    |
| > _                                                                          |
+------------------------------------------------------------------------------+
```

---

## 4. Surface 2 — Desktop GUI (`40.surfaces.desktop_gui`)

Canonical implementation: [`src/app/llm_caret/cs_gui.spl`](../../src/app/llm_caret/cs_gui.spl), [`src/app/llm_caret/cs_gui_native_host.spl`](../../src/app/llm_caret/cs_gui_native_host.spl), [`src/app/llm_caret/cs_launch_modal.spl`](../../src/app/llm_caret/cs_launch_modal.spl), and A2UI live host [`src/app/llm_caret/a2ui/cs_live_host.spl`](../../src/app/llm_caret/a2ui/cs_live_host.spl).

- **Modes:** `--gui-native` (Engine2D/Skia OS window), `--gui` / `--gui-frame-once` (offscreen frame), `--a2ui` / `--a2ui-json` / `--a2ui-html` (declarative A2UI surfaces).
- **Parity:** Mirrors TUI roster, detail, quota freshness, live agent output, approval banners, and composer. Launch modal drives provider/account/host/mode selection (Modes 1, 2, 3) with explicit conflict warnings.

```text
+------------------------------------------------------------------------------+
| [Caret Suite]  Session: caret  | Mode: Mode 2 (cs_server)  | [+ Launch] [⚙] |
+-----------------------+------------------------------------------------------+
| PROFILES & ROSTER     | LIVE AGENT VIEWPORT  [agy/personal · verified]       |
|  [●] agy/personal     |   Antigravity CLI 1.6.4                              |
|      g-5h:55% wk:82%  |   ormastesqq@gmail.com                               |
|  [ ] agy/work         |   > hello                                            |
|      action_required  |     HELLO_FROM_CS_AGY                                |
|  [ ] slang/local      |                                                      |
|      coder listed     +------------------------------------------------------+
|                       | COMPOSER  [Target: agy/personal v]                   |
| REQUIRED ACTIONS (1)  | [ Type message or command...                ] [Send] |
|  • Authorize agy/work +------------------------------------------------------+
+-----------------------+------------------------------------------------------+
```

---

## 5. Surface 3 — Mobile GUI (Future, `40.surfaces.mobile_gui_future`)

Designed from day one to reuse `30.app_core` A2UI screen tables and `simple-cs-server` `/v1/*` + `/cs/v1/*` HTTP/TLS endpoints with **zero mobile-only business logic**.

### Hard Security & UX Constraints
- **Mode 2 (`specified_server`) ONLY:** Mobile connects to an authenticated TLS `simple-cs-server` gateway (paired with single-use SHA-256-hashed pairing code). No local PTY/tmux daemon or model loading on device.
- **External Browser OAuth:** Uses OS-managed `ASWebAuthenticationSession` (iOS) / Android Custom Tabs (never embedded WebViews, complying with Google OAuth policies).
- **Touch Accessibility:** Minimum `44pt × 44pt` hit targets; safe-area insets; high-contrast badges for `verified`, `stale`, `unknown`, `action_required`.
- **Approvals Inbox:** Consumes memory-only `/cs/v1/approvals` single-winner claims for remote login/permission handoff without leaking private URLs or codes in push notifications.

### Responsive Breakpoints

**Phone (`< 600dp` width — bottom-tab single pane):**
```text
+------------------------------+
| Caret Suite  [● cs_server]   |
+------------------------------+
|  agy/personal                |
|  ● verified  ·  g-5h 55%     |
|  ──────────────────────────  |
|  > hello                     |
|    HELLO_FROM_CS_AGY         |
|                              |
|  [ Authorize agy/work  →  ]  |
+------------------------------+
| [Roster] [Agent*] [Send] [!] |
+------------------------------+
```

**Tablet (`>= 600dp` width — 2-pane split matching Desktop `cs_dashboard`):**
```text
+------------------------------------------------------------------------------+
| Caret Suite  [● cs_server TLS]   [Profile: agy/personal v]   [Approvals (1)] |
+-------------------------+----------------------------------------------------+
| ROSTER                  | AGENT  agy/personal (verified)                     |
|  [●] agy/personal  55%  |   > hello                                          |
|  [ ] agy/work      [!]  |     HELLO_FROM_CS_AGY                              |
|  [ ] slang/spark  coder |                                                    |
|                         +----------------------------------------------------+
| QUOTA / TELEMETRY       | [ Message agy/personal...                 ] [Send] |
|  g-5h: 55%  g-wk: 82%   |                                                    |
+-------------------------+----------------------------------------------------+
```

---

## 6. Verification Checklist (Multi-Surface)
- **TUI:** Verify `cs_frame_rows` renders 2-column split at `>= 60` cols, `maximized`, `minimized`, and single-column `< 60` cols; never create a duplicate TUI shim outside `cs_dashboard.spl`.
- **Desktop GUI:** Verify `cs_render_gui_frame` produces non-empty frame and A2UI emits `sendDataModel: false` with default-deny regions.
- **Mobile (Phase 3 gate):** Verify `< 600dp` phone tabs and `>= 600dp` tablet split render strictly from `caret_screen_sdn_v1()` + `cs_server` TLS with zero local daemon/PTY requirement and external-browser OAuth handoff.
