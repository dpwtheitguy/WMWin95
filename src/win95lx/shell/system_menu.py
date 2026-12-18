"""Windows 95 system-menu profiles and Move/Size interaction."""

from dataclasses import dataclass

COMMANDS = (
    ('restore', 'Restore', 'r'), ('move', 'Move', 'm'),
    ('size', 'Size', 's'), ('minimize', 'Minimize', 'n'),
    ('maximize', 'Maximize', 'x'), ('close', 'Close', 'c'),
)
MNEMONIC_INDEXES = {label: label.casefold().index(mnemonic)
                    for _, label, mnemonic in COMMANDS}
# GTK's menu host has a separate, still-unqualified layout. Keep this measured
# Explorer width scoped to the internal renderer rather than changing that host.
MENU_WIDTH = 126
EXPLORER_MENU_WIDTH = 127
ARROWS = {'Left':(-8,0), 'Right':(8,0), 'Up':(0,-8), 'Down':(0,8)}


def action_for_mnemonic(rows, key):
    """Resolve a control-menu key only through a currently enabled row."""
    if not isinstance(key, str) or len(key) != 1:
        return None
    command = next((command for command, _, mnemonic in COMMANDS
                    if mnemonic == key.casefold()), None)
    if command is None:
        return None
    for row in rows:
        if row is None:
            continue
        action = row[1]
        if action and action[0] == 'system-command' and action[2] == command:
            return action
    return None


def options(*, resizable, minimizable, maximized):
    available = (maximized, not maximized, resizable and not maximized,
                 minimizable, resizable and not maximized, True)
    return tuple((*command, enabled) for command, enabled in zip(COMMANDS, available))


@dataclass
class WindowOperation:
    command: str
    original: tuple[int, int, int, int]
    current: tuple[int, int, int, int]
    pointer: tuple[float, float]
    remainder: tuple[float, float] = (0.0, 0.0)

    @classmethod
    def begin(cls, command, bounds, pointer):
        return cls(command, tuple(bounds), tuple(bounds), pointer)

    def step(self, dx, dy, screen):
        x, y, width, height = self.current
        screen_width, screen_height = screen
        if self.command == 'move':
            x = min(max(0, x+dx), max(0, screen_width-80))
            y = min(max(0, y+dy), max(0, screen_height-50))
        else:
            width = max(160, min(width+dx, screen_width-x))
            height = max(110, min(height+dy, screen_height-28-y))
        self.current = x, y, width, height
        return self.current

    def motion(self, x, y, screen):
        start_x, start_y = self.pointer
        self.pointer = x, y
        dx=x-start_x+self.remainder[0]
        dy=y-start_y+self.remainder[1]
        whole_x,whole_y=int(dx),int(dy)
        self.remainder=dx-whole_x,dy-whole_y
        return self.step(whole_x,whole_y,screen)
