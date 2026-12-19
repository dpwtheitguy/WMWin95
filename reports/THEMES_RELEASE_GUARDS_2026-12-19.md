# Themes source release guard — 19 December 2026

The first source-only archive accidentally included105 cached Python bytecode files from a frozen export. The guest's exact-member check rejected it before extraction or activation. The failed archive and rejection remain under `private/saver-user-release-20261219`; the corrected delivery has a distinct identity.

`tools/release_archive.py` now builds only from the exact reviewed source inventory. It verifies input hashes and modes, checks inputs again after packaging, verifies every archive member and the exact manifest bytes, and publishes atomically without overwriting another file. It excludes cached bytecode and refuses source symlinks, an output inside the source tree and existing output links. It requires no additional runtime package.

Ten regression tests pass, including stale caches, unreviewed source, changed source, executable modes, concurrent publication, dangling output links and mutation during packaging. The final tool reproduces the delivered archive byte-for-byte: SHA256 `5c30fd913141bd16571c3df966e0b7a9309b4c7c7aa9c9464fe8fdca38f910e6`. See `archive-v2-final-tool-proof.json` in that private packet.

This is a packaging acceptance gate, not visual or functional applet acceptance. Guest verification and interaction tests remain mandatory.
