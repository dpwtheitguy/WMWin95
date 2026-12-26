"""Start menu entries and geometry measured against the 800×600 reference."""

# Each row has a native icon, mnemonic, and either an action or submenu.
ROWS = (
    ('Programs', 20, 'p', None),
    ('Favorites', 'favorites', 'a', None),
    ('Documents', 21, 'd', None),
    ('Settings', 'settings', 's', None),
    ('Find', 'find', 'f', None),
    ('Help', 24, 'h', ('help',)),
    ('Run...', 25, 'r', ('run',)),
    ('Suspend', 26, 'n', ('suspend',)),
    ('Shut Down...', 28, 'u', ('shutdown',)),
)
SUBMENUS = {
    0: (('Accessories', 4, ('submenu', 'accessories')),),
    'accessories': (
        ('Games', 4, ('submenu', 'games')),
        ('Calculator', 'calc', ('accessory', 'calc')),
        ('Notepad', 'notepad', ('accessory', 'notepad')),
        ('WordPad', 'wordpad', ('accessory', 'wordpad')),
    ),
    'games': (('Minesweeper', 'winmine', ('accessory', 'winmine')),),
    1: (('My Computer', 'computer', ('open', 'computer')),
        ('Control Panel', 36, ('open', 'control'))),
    2: (('(C:)', 9, ('open', 'drive')),),
    # Folder Options and Active Desktop remain hidden until their pages work.
    # Display belongs inside Control Panel, not directly in this submenu.
    3: (('Control Panel', 36, ('open', 'control')),
        ('Printers', 'cpl-printers', ('open', 'printers')),
        ('Taskbar & Start Menu...', 40, ('taskbar-properties',))),
    4: (('Files or Folders...', 23, ('find',)),),
}
FALLBACK_ICONS = {'favorites': 4, 'settings': 22, 'find': 23}
WIDTH = 148
HEIGHT = 339
ROW_HEIGHT = 36


def row_top(menu_top, index):
    return menu_top + 3 + index * ROW_HEIGHT + (9 if index >= 7 else 0)


from dataclasses import dataclass

@dataclass(frozen=True)
class RootLayout:
    width:int
    height:int
    row_height:int
    content_left:int
    text_left:int
    icon_left:int
    separator_gap:int
    small:bool=False
    ie4:bool=True

    def row_top(self,top,index):
        position=index-int(not self.ie4 and index>1)
        return top+(2 if self.small else 3)+position*self.row_height+(self.separator_gap if index>=7 else 0)

# Independently captured OSR2.5 IE4 compact menu: no vertical branding,
# 20px rows and an 8px separator band. Classic uses different metrics.
LARGE=RootLayout(WIDTH,HEIGHT,ROW_HEIGHT,24,63,29,9)
SMALL=RootLayout(107,194,20,3,26,8,8,True)

def layout(small=False,ie4=True):
    from dataclasses import replace
    result=SMALL if small else LARGE
    return result if ie4 else replace(result,height=result.height-result.row_height,ie4=False)
