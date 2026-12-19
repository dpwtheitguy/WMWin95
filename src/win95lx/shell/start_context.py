"""Classic Start button and shortcut context menus."""

from win95lx.shell.widgets import menu_frame
from win95lx.control_panel.theme_appearance import appearance
from win95lx.shell.system_menu import MNEMONIC_INDEXES


def cursor_popup_origin(x,y,width,height,screen_width,screen_height):
    """Measured Win95 taskbar TrackPopupMenu placement at screen edges."""
    if x+width>screen_width:x-=width
    return (max(0,min(int(x),screen_width-width)),
            max(0,min(int(y),screen_height-height)))


class StartContext:
    def __init__(self, x, y, rows, width, screen_width, screen_height, *, cursor_anchor=False, default_index=0, text_offset=23, mnemonics=False, activate_on_release=False):
        self.rows = rows
        self.width = width
        self.height = 6 + sum(9 if row is None else 17 for row in rows)
        self.x = max(0, min(int(x), screen_width-width))
        self.y = max(0, min(int(y), screen_height-self.height))
        if cursor_anchor:
            self.x,self.y=cursor_popup_origin(x,y,width,self.height,screen_width,screen_height)
        self.text_offset=text_offset;self.mnemonics=mnemonics;self.activate_on_release=activate_on_release
        self.default_index=default_index
        self.selected = None

    def entries(self):
        y = self.y + 3
        for row in self.rows:
            yield y, row
            y += 9 if row is None else 17

    def at(self, x, y):
        if self.x+3 <= x < self.x+self.width-3:
            for yy, row in self.entries():
                if row and row[1] and yy <= y < yy+17:
                    return yy, row
        return None

    def draw(self, painter):
        menu_frame(painter,self.x, self.y, self.width, self.height)
        for index, (y, row) in enumerate(self.entries()):
            if row is None:
                painter.fill(self.x+3, y+3, self.width-6, 1, 'ButtonShadow')
                painter.fill(self.x+3, y+4, self.width-6, 1, 'ButtonHilight')
                continue
            label, action = row
            selected = self.selected == y
            if selected:
                painter.fill(self.x+3, y, self.width-6, 17, 'Hilight')
            from win95lx.shell.command_button import parse_label
            text,mnemonic=parse_label(label) if self.mnemonics else (label,None)
            color='HilightText' if selected else 'MenuText' if action else 'GrayText'
            bold=index==self.default_index
            painter.text(text,self.x+self.text_offset,y+1,color,bold=bold)
            if mnemonic is not None:
                prefix=painter.font.width(text[:mnemonic])+int(bold)*mnemonic
                painter.fill(self.x+self.text_offset+prefix,y+13,painter.font.width(text[mnemonic])+int(bold),1,color)


class SystemContext(StartContext):
    """The control menu drawn below an internal window's title-bar icon."""

    def __init__(self, win, rows, width, screen_width, screen_height, *, keyboard=True):
        maximized = getattr(win, 'restored_bounds', None) is not None
        super().__init__(win.x+(0 if maximized else 4), win.y+(18 if maximized else 22),
                         rows, width, screen_width, screen_height)
        self.window = win
        self.selected = self.y+3 if keyboard else None

    def draw(self, painter):
        menu_frame(painter,self.x, self.y, self.width, self.height)
        painter.fill(self.x+self.width-1,self.y,1,1,'ButtonDkShadow')
        painter.fill(self.x,self.y+self.height-1,1,1,'ButtonDkShadow')
        for y, row in self.entries():
            if row is None:
                painter.fill(self.x+3, y+3, self.width-6, 1, 'ButtonShadow')
                painter.fill(self.x+3, y+4, self.width-6, 1, 'ButtonHilight')
                continue
            label, action = row
            selected = self.selected == y
            if selected:painter.fill(self.x+3, y, self.width-6, 17, 'Hilight')
            color = 'GrayText' if action is None else 'HilightText' if selected else 'MenuText'
            bold = label == 'Close'
            def text(dx,dy,ink):
                painter.text(label,self.x+24+dx,y+1+dy,ink,bold=bold)
                index=MNEMONIC_INDEXES.get(label)
                if index is not None:
                    prefix=painter.font.width(label[:index])+int(bold)*index
                    painter.fill(self.x+24+dx+prefix,y+13+dy,painter.font.width(label[index])+2*int(bold),1,ink)
            if action is None and not selected and appearance.color('Menu')==appearance.color('ButtonFace'):text(1,1,'ButtonHilight')
            text(0,0,color)
            if bold:painter.text('Alt+F4',self.x+75,y+1,color,bold=True)
