# Repository GTK/color documentation audit

Full audit: FAILED.740 authored code files scanned,937 findings total.818
production sites are unreviewed:165 GTK construction/subclass sites and653 local
or fixed-color sites.100 unreviewed test/development sites are reported separately.
Two documented exceptions and17 shared implementation/adapter sites are recorded.
These are static occurrences, not counts of defective controls or proven visual
bugs. Private/ignored/generated files are outside the authored-code scan.

The first pass found406 production sites. Later detection added legacy fixed-color
aliases/bindings, raising the queue to818. This is expanded detection, not818
new regressions. Initial and successor reports remain private, not overwritten.

Highest-volume production modules:Event Viewer92,shared dialogs73,Calculator61,
WordPad54,accessories53,Minesweeper37,Notepad30. Start by reviewing their actual
surfaces, replacing bypasses with the shared library and qualifying rendered
colors/input. Do not turn each occurrence into an automatic exception comment.

Implemented tools/audit_gtk_usage.py: Python AST GTK aliases/constructors/factories,
scoped shared adapters, manual GTK overrides, numeric Cairo colors, painter color
literal tuples, literal bindings, legacy imported fixed aliases, CSS hex/named/rgb
literals, GtkBuilder XML and ordinary JS Gtk construction. Dynamic/template/custom
rendering still needs review; the script is not a complete semantic GTK tracer.

Exception comments use win95lx-theme-allow[gtk] or [color], a specific because
justification, at least7words/35characters and no TODO/TBD/placeholder. Only real
adjacent comments or a comment attached to the exact embedded CSS constant count.
Strings masquerading as comments, distant/file-level waivers and wrong kinds do
not waive a site. Reviewers must still verify the reason; syntax is not truth.
Two examples were actually documented: the shared SystemDialog base binds roles
at construction while retaining GTK lifecycle; the A8 coverage mask's white is
nonvisible alpha tagging. No runtime code was changed for those annotations.

Passed:411 combined regressions.52 tooling checks include27 audit cases and two
reuse-gate exception integration cases. Tests cover aliases/factories, static
queries, literal/named/dynamic colors, CSS block scoping, real comments vs marker
strings, invalid reasons, removed exceptions, duplicate sites and actual Git
index cases with missing files or unstaged fixes. The staged map/index are read;
full existing debt is not accepted simply because it existed in HEAD.

The pre-commit hook now runs reuse and staged-new color/GTK checks. make check
and check-ui include the new regression gate. make audit-gtk-themes runs the full
report and remains failed while production debt exists. Both modified skills
validate; exact comment policy is docs/GTK_THEME_EXCEPTIONS.md. This development
scan is not loaded in runtime clicks/paint. No native visual or performance
acceptance is inferred, and no user VM/main/browser changes were made.

Evidence: private/gtk-audit-20261227/full-final.json and subsequent final source
receipt, per-file hashes, tests-v5, all-final and new-gate logs. Full report exits1
intentionally; new guard passes with0 new undocumented sites. This distinction
must remain in future status reporting.
