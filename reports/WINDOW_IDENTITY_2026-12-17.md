# Distinct window identity — 17 December 2026

Window models now compare by object identity. Previously, dataclass value equality could make list.remove close the first identical window instead of the active window, lose an instance during cycling, or mistake a closed instance for a live owner. Explicit singleton opening policy is unchanged.

Six new unit regressions cover active close, cycling three identical models, specific removal, stale membership, selection ownership and singleton reuse. The old implementation failed five of these six cases; the fix passes all six. A pinned copy of installed release `2ac728998624758e` plus only this model change passes 35 relevant unit tests. Draft view-mode tests requiring an unshipped module are excluded from that count.

Owned, disposable Xvfb checks at 800×600 and 1280×720 send XTest mouse clicks to Close and Alt+Tab key events through the actual shell. Both preserve the correct object identities. The test deliberately constructs identical models; it does not claim ordinary duplicate-window entry or human-input acceptance. Screenshots and source fingerprints are retained in `private/window-identity-20261216/ui-800x600/` and `ui-1280x720/`. Scope audit `private/window-identity-20261216/scope.json` confirms the installed candidate changes only `win95lx/shell/model.py`.

This change alters no control geometry, artwork or renderer. No new Windows visual parity or performance claim is made. No new runtime dependency is introduced. The GUI harness uses existing development Xvfb/XTest dependencies and refuses a non-owned display. The test VM has not been updated by this change; deployment and guest validation remain pending. The broader folder migration remains private and incomplete.
