# GTK and color exception policy

Use the shared control library and semantic global appearance settings by default.
If GTK construction or a fixed/local color is intentionally different, explain
why beside that code. Registration in a map, a previous commit, or a green unit
test does not constitute an exception or native visual acceptance.

```python
# win95lx-theme-allow[color]: because this A8 mask encodes alpha coverage rather than visible system colors.
tags.set_source_rgb(1, 1, 1)
```

```python
# win95lx-theme-allow[gtk]: because this shared base binds system roles before showing children while retaining GTK modal ownership.
class SystemDialog(Gtk.Dialog):
    ...
```

A real comment on the same or immediately preceding line applies to the matching
kind only. For embedded Python CSS, a comment immediately before its string
constant applies only to that literal block. An explanatory marker in a string
is not a comment. CSS/JS/XML use their normal comment syntax. Require “because,”
a specific justification of at least seven words/35 characters, and no TODO,
TBD or placeholder. Those checks enforce presence/placement, not truth: reviewers
must verify that the explanation fits the code. Include a source/reference link
for intentional historical behavior where available. Missing adapters, deadlines or “fix later” are not acceptable reasons; create the
shared control first. Do not bulk-annotate legacy
sites merely to make the scan green.

## Commands and hooks

- `python3 tools/audit_gtk_usage.py --output /absolute/private/fresh.json` scans
  all authored code discovered by Git, including nonignored new files. It saves
  source hashes, owner/line/snippet, category, status and reason. It exits1 while
  unreviewed production findings remain. That is the actual full-audit status.
- `make audit-gtk-themes` writes a fresh report under private/ and performs the
  same full audit. It is expected to fail until the existing queue is reviewed.
- `make check-gtk-theme-new` audits all source but blocks only new unreviewed
  production sites relative to HEAD. Existing unresolved sites stay in the full
  report; they are not accepted or hidden by a baseline file.
- The pre-commit hook runs both the control-reuse guard and
  `audit_gtk_usage.py --staged-new`. It reads staged code and staged inventory.
  Unstaged fixes, unstaged exceptions and absent worktree files cannot mask staged
  code. Removing a valid justification makes the site a regression.

The current worktree hook is already enabled. Other updated checkouts use
`make install-control-hooks`, which preserves a different existing hooksPath.

## Detection and limits

Python AST detection resolves GTK import aliases, direct constructors, factories
and raw subclasses. It distinguishes constructors from static queries such as
Gtk.Window.list_toplevels. Known nonvisual/layout infrastructure is separate.
Known SystemDialog descendants and named shared implementations are recorded as
shared control paths; this is routing metadata, not a rendering pass.

Color detection covers literal CSS hex/named/rgb values, GTK override/modify APIs,
Cairo numeric colors, painter literal tuples, literal color bindings and legacy
fixed-color aliases imported from shell.widgets. GtkBuilder object definitions
and ordinary Gtk constructors in JS are included. Python/CSS/JS/XML comments are
parsed as comments rather than accepting marker strings.

This is a static risk audit. It cannot prove dynamic factory behavior, complete
color-data propagation, or whether every named value is visible rather than a
mask/asset. Computed colors, template interpolation and custom painters still
need review. Test and development fixtures appear in reports separately; their
intentional wrong inputs do not block production commits. Ignored private media,
vendored/generated trees and non-code documentation are not scanned. Runtime UI
never loads the audit or comment manifest.
