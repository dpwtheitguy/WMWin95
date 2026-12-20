"""The small Win95 WINVER dialog, with honest Win95LX identity.

Native OSR2.5 controls were measured separately in Classic, IE4 and Plus.
The original period icon is retained; text identifies the actual Win95LX system.
"""
from importlib.metadata import PackageNotFoundError, version
import cairo
from win95lx.apps.property_sheet import PropertySheet
from win95lx.control_panel.theme_appearance import appearance
from win95lx.shell.command_button import draw_command_button, metrics
from win95lx.shell.widgets import Painter


def build_identity():
    try:
        return 'Win95LX ' + version('win95lx')
    except PackageNotFoundError:
        return 'Win95LX Development Edition'


class WinverWindow(PropertySheet):
    title = 'Windows'
    size = (306, 155)
    tabs = ()
    buttons = ()

    def __init__(self, shell):
        self.identity = build_identity()
        self.icon = cairo.ImageSurface.create_from_png(str(shell.assets / 'winver-icon-32.png'))
        if (self.icon.get_width(), self.icon.get_height()) != (32, 32):
            raise ValueError('The prepared Winver icon must be32x32 pixels')
        super().__init__(shell)
        self.focus_action = ('ok',)

    def load_frames(self):
        return []

    @property
    def content_labels(self):
        return (self.identity, 'Win95LX Compatibility Edition for Linux')

    @property
    def physical_size(self):
        font = appearance.font('message', self.shell.font)
        extra = max(0, font.height - 13)
        return (max(self.size[0], max(font.width(label) for label in self.content_labels) + 16),
                self.size[1] + self.body_offset + extra * 2)

    def _appearance_event(self, handler, area, event):
        return handler(area, event)

    def _appearance_draw(self, area, cr):
        return self.draw(area, cr)

    def draw(self, _area, cr):
        p = Painter(cr, self.shell.font)
        width, height = self.physical_size
        delta = self.body_offset
        self.hits = []; self.disabled = []; self.command_actions = {('ok',), ('cancel',)}
        self.command_mnemonics = {}
        p.window_frame(0, 0, width, height)
        p.fill(0, height - 1, 1, 1, 'ButtonDkShadow')
        p.fill(3, 3, width - 6, 17 + delta,
               'ActiveTitle' if self.caption_active else 'InactiveTitle')
        font = appearance.font('caption', self.shell.font)
        p.text(self.title, 5, 3 + max(0, (17 + delta - font.height) // 2),
               'TitleText' if self.caption_active else 'InactiveTitleText', role='caption',
               bold=font is self.shell.font)
        close = (width - 21, 4 + delta // 2, 16, 14)
        p.caption_button('close', *close[:2])
        self.hit((3, 3, width - 27, 17 + delta), ('caption',))
        self.hit(close, ('cancel',))
        # Preserve both native static fields and the actual period32px icon.
        # Adapt the two text fields to factual Win95LX identity rather than
        # claiming Microsoft's operating-system ownership or license details.
        message_font = appearance.font('message', self.shell.font)
        extra = max(0, message_font.height - 13)
        self.body_fields = ((3, 30 + delta, width - 6, 16 + extra),
                            (3, 98 + delta + extra, width - 6, 16 + extra))
        for index, (label, y) in enumerate(zip(self.content_labels, (30, 98))):
            y += delta + index * extra
            x = max(6, (width - message_font.width(label)) // 2)
            p.text(label, x, y, 'ButtonText', role='message')
        self.icon_rect = (141 + (width - 306) // 2, 56 + delta + extra, 32, 32)
        p.image(self.icon, *self.icon_rect[:2])
        rect = ((width - 48) // 2, height - 37, 48, 26)
        self.hit(rect, ('ok',), command=True)
        focused = self.caption_active and self.focus_action == ('ok',)
        pressed = self.pressed == ('ok',) and self.press_inside
        draw_command_button(p, '', rect, default=True, focused=focused, pressed=pressed)
        # WINVER is a16-bit NE dialog with a26px command HWND. Its measured
        # text cell is one pixel below the shared23px Win32/CPL button rule.
        # Keep the native border/focus/pressed painter and scope this offset.
        text = metrics(message_font, 'OK', rect, default=True, focused=focused, pressed=pressed)
        p.text('OK', text.text_origin[0], text.text_origin[1] + 1, 'ButtonText', role='message')
        return False

    def focus_order(self):
        return [('ok',)]

    def help(self):
        from win95lx.apps.dialogs import message_box
        from gi.repository import Gtk
        message_box(self, 'Windows', 'Win95LX is a Linux desktop with Windows 95-style controls. '
                    'This dialog reports the installed Win95LX package identity. '
                    'Use msinfo32 for actual computer and Linux system information.', Gtk.MessageType.INFO)
