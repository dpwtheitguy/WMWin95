---
name: win95lx-apps
description: Build or extend Win95LX Retro applications, applets and their packages, including native controls, theme inheritance and Start Run launch acceptance.
---

# Build Win95LX Retro apps

Read the checkout's AGENTS.md, WIN95LX_PLAN.md and
docs/agents/windows95-fidelity-engineer.md. Reuse the control toolbox and the
win95lx-controls, win95lx-themes and win95lx-focus workflows where applicable.
Keep actual effects, input, errors, persistence and native visuals in the
acceptance evidence; a working subset remains incomplete.

## Required Start → Run entry point

User requirement,20 December2026:every Retro app we build and install must be
launchable through Start → Run using its traditional Windows command. Ordinary
Linux apps are exempt from this requirement.

- Preserve the original command and its applicable `.exe` form,case-insensitively.
  Microsoft Word uses `winword` and `winword.exe`;do not repoint WordPad's
  existing `write`/`wordpad` aliases. For a new Retro app without a historical
  command,choose and document a stable Windows-style name without collisions.
- Applets retain their native `control`/CPL entry points;do not invent executable
  aliases for DLL/CPL names merely to satisfy this gate.
- Include the package entry point and Run registration in installation/upgrade
  work. A binary on PATH,a desktop shortcut or direct process launch does not
  prove that the Win95LX Run dispatcher can launch it.
- Resolve the executable name independently from arguments. Preserve argument
  and filename case;pass an argument vector rather than shell-evaluating input.
  Where file arguments are supported,test a quoted filename containing spaces.
- Respect optional-component availability and preserve unrelated aliases/user
  shortcuts during upgrade/removal. Use win95lx-start-menu for menu placement.

Before accepting the app,add resolver/unit regressions for both command forms,
case handling and collisions. In a packaged guest,open Start → Run and launch
each form,then verify the correct app/window opens. Check missing/uninstalled
handling and upgrade/removal where supported. Record command names,package
identity,actual launch evidence and unresolved gaps in the feature ledger.
The ledger records acceptance;it is not the runtime alias registry.

## External windows and taskbar lifecycle

For packaged Retro apps and ordinary native Linux apps, use
`docs/EXTERNAL_WINDOW_ACCEPTANCE.md` in the active checkout. Require separate
managed-WM and genuine no-WM evidence for minimize/task retention/one-click
restore, covered-window activation, exact bounds/work area and actual focus.
A disappearing window may be covered while its process remains alive. Record
root stacking, mapping, WM_STATE, _NET_WM_STATE and process identity separately.
Keep generic standards-based management separate from a private app adapter;
Retro's task command/class restrictions do not apply to arbitrary Linux apps.
Installation does not fix already-running old engines without controlled relaunch.
Keep test HOME/config/cache,0700 runtime and DBus isolated. The linked matrix
covers multiwindow/modal/teardown, dock policy, popup and performance gates;
missing gates remain not_tested. Normal Linux apps remain exempt from Retro Run
aliases. Use the receipt tools to reduce repeated diagnosis, not to replace input.

Before implementing visible controls, query the active checkout's
`config/control-map.json` with `tools/check_control_reuse.py --lookup`. Reuse
first; if no adapter exists, build/register/test the shared control before the
consumer. Use SystemDialog for new GTK child sheets rather than local CSS.
Run the control-reuse gate; it detects new raw GTK paths, not pixel correctness.

## Document every deliberate GTK/color exception

Run `tools/audit_gtk_usage.py --output /absolute/private/fresh.json` for the full
authored-repo review queue, and `make check-gtk-theme-new` before committing.
Default to the shared control library and global appearance roles. A deliberate
raw GTK or fixed-color exception needs a real adjacent comment:
`# win95lx-theme-allow[color]: because this A8 mask encodes alpha coverage rather than visible system colors.`
Use `[gtk]` for GTK construction and `[color]` for local/fixed color. Explain the
specific reason and reference native/source evidence where relevant. Do not use
TODOs, generic approval text, a marker string, or a broad file-level waiver. A
comment before a CSS constant covers that literal block only. The staged hook
rejects new undocumented sites and loss of a documented exception; unchanged
legacy findings stay visible as debt. The audit covers test/development sources
separately and excludes ignored private/generated trees. Static comments and
shared registration never establish rendered/native acceptance.
