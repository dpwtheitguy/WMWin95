# Recycle Bin sound audit

Windows95 has an `Explorer\EmptyRecycleBin` sound event. The original extracted
MMOPT.INF maps its default/current sound to `media\ding.wav`:
`private/cabsets/windows95/mmopt.inf:152` and`:160`. The separately extracted
RTM and OSR1 MMOPT.INF files agree (`windows95-rtm-all` lines152/160;
`windows95-osr1-all` lines223/231). These are installation-source findings,
not RTM/OSR1 runtime VM acceptance.

Plus themes override this event. For example original Nature and Leonardo da
Vinci theme files name their own `... empty recycle bin.wav` in their
`AppEvents\Schemes\Apps\Explorer\EmptyRecycleBin\.Current` section. Do not
replace the Win95 default with the later Windows98 `recycle.wav`: the extracted
Win98 SE MMOPT.INF uses that separate mapping (line73/82).

The current implementation already has the correct default (`sound-ding.wav`),
uses the applied sound mapping, and requests `EmptyRecycleBin` only after at
least one actual deletion in an Empty command. It does not play it for Cancel,
an already empty bin, restoring, or ordinary selected permanent deletion. If
some deletions fail, it reports those errors and emits one event for completed
deletions. The partial-result policy is current implementation behavior; it has
not been compared to a native partial-delete failure.

Added `tests/test_recycle_sound.py`: eleven tests execute the actual shell
handler with disposable collaborators, covering success/order/once, Cancel,
empty, all-failed, partial failure, selected deletion, restore, default routing,
No Sounds, custom/Plus WAV routing, and unavailable audio. Existing thirteen
sound-preferences tests also pass. No production mapping change was necessary.
Private test logs, source hashes and counts are in
`private/recycle-sound-audit-20261211/`.

Actual guest audibility remains to be verified by the VM owner. Check the
applied `sounds.json` event, installed WAV, playback executable/service, mute and
volume, then empty a disposable nonempty bin through the normal UI. Source and
mocked playback tests do not prove audible guest output. No VM was controlled
and no dependency or asset was added in this audit.

Actual guest playback: private/taskbar-followup-20261211/recycle-audio.json records applied Windows Default ding.wav, successful playback exit0 and sink volume40% (unmuted). One existing Trash entry was preserved; no Empty All operation was performed on user data. This establishes the playback service path, not host loudspeaker audibility.
