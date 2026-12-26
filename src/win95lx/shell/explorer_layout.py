"""IE4 band allocation from realized control metrics, without theme-name offsets.

The live appearance producer is a separate gate. Defaults preserve stock chrome;
passing native metrics exercises the candidate consumer, not Themes Apply.
"""
from dataclasses import dataclass
from win95lx.shell.window_caption import CaptionMetrics


@dataclass(frozen=True)
class IE4Metrics:
    caption: CaptionMetrics = CaptionMetrics()
    header_font_height: int = 13
    menu_font_height: int = 13
    status_font_height: int = 13
    toolbar_button_height: int = 40

    def __post_init__(self):
        if type(self.caption) is not CaptionMetrics:
            raise TypeError('Realized caption metrics are required.')
        for value in (self.header_font_height, self.menu_font_height,
                      self.status_font_height, self.toolbar_button_height):
            if type(value) is not int or not 1 <= value <= 128:
                raise ValueError('Invalid realized band font height.')

    def layout(self, x, y, width, height, *, toolbar=True, address_bar=True, classic=False):
        if any(type(v) is not int for v in (x, y, width, height)):
            raise ValueError('Integer Explorer window bounds are required.')
        fx, fy = self.caption.frame_x, self.caption.frame_y
        if width < 2*fx or height < 2*fy:
            raise ValueError('Explorer bounds do not contain their frame.')
        if type(toolbar) is not bool or type(address_bar) is not bool:
            raise TypeError('Band visibility must be Boolean.')
        left, inner_width = x+fx, width-2*fx
        top = y+fy+self.caption.height
        menu = (left, top, inner_width, max(20,self.menu_font_height+7) if classic else max(22, self.menu_font_height+6)+2)
        top += menu[3]
        tools = (left, top, inner_width, self.toolbar_button_height+6 if toolbar else 0)
        top += tools[3]
        address = (left, top, inner_width,
                   max(26, self.header_font_height+8) if address_bar else 0)
        top += address[3]
        status_height = max(self.caption.icon_height+4, self.status_font_height+7)
        status = (left, y+height-fy-status_height, inner_width, status_height)
        view = (left, top, inner_width, max(0, status[1]-top))
        interior = (left+2, top+2, max(0, inner_width-4), max(0, view[3]-4))
        return IE4Layout(menu, tools, address, status, view, interior)


@dataclass(frozen=True)
class IE4Layout:
    menu: tuple
    toolbar: tuple
    address: tuple
    status: tuple
    view: tuple
    interior: tuple
