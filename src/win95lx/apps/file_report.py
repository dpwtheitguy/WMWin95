"""Details view for the 96 dpi Plus common dialog. No filesystem work in draw."""
from dataclasses import dataclass
from datetime import datetime
from functools import lru_cache
from itertools import accumulate
from hashlib import sha256
import json
from pathlib import Path

from gi.repository import Gdk, Gtk, GLib
from win95lx.control_panel.regional_preferences import RegionalPreferences
from win95lx.shell.scrollbar import VerticalScrollbar, draw_scrollbar_face


_METADATA = 'bb2905069051b4f0a532238f7b1b8ab450f0775c3c16f7191f18419555d4f503'
COLUMNS = (('Name', 120), ('Size', 60), ('Type', 120), ('Modified', 120))


@lru_cache(maxsize=2)
def installed_definitions(assets):
    """Only the catalog bound to the measured Plus installer carries these facts."""
    try:
        with (assets / 'theme-definition-metadata.json').open('rb') as stream:
            data = stream.read(8193)
    except OSError:
        return {}
    if sha256(data).hexdigest() != _METADATA:
        return {}
    return json.loads(data)['definitions']


@dataclass(frozen=True)
class Details:
    name: str
    size: int | None
    modified: datetime | None
    directory: bool

    @property
    def kind(self):
        return 'File Folder' if self.directory else 'Desktop Theme File'

    def fields(self, region):
        amount = '' if self.size is None else str((self.size + 1023) // 1024) + 'KB'
        stamp = ''
        if self.modified is not None:
            stamp = region.date(self.modified) + ' ' + region.short_time(self.modified)
        return amount, self.kind, stamp

    def key(self, column):
        primary = (self.name.casefold(), self.size, self.kind, self.modified)[column]
        return not self.directory, primary is None, primary, self.name.casefold(), self.name


def metadata(row, catalog):
    filename, path, directory = row[:3]
    try:
        st = Path(path).stat()
    except FileNotFoundError:
        fact = catalog.get(filename)
        if fact and not directory:
            # The measured installation writes the date-only INF entry as local midnight.
            return Details(filename, fact['bytes'], datetime.fromisoformat(fact['date']), False)
    except OSError:
        pass
    else:
        try:
            modified = datetime.fromtimestamp(st.st_mtime)
        except (OSError, ValueError, OverflowError):
            modified = None
        return Details(filename, None if directory else st.st_size, modified, directory)
    return Details(filename, None, None, directory)


def fit(font, title, space):
    if font.width(title) <= space:
        return title
    left = space - font.width('...')
    for i, char in enumerate(title):
        left -= font.glyph(char)[0]
        if left < 0:
            return title[:i] + '...'
    return title


def horizontal(p, bar, pos, y):
    length = bar.height
    p.fill(0, y, length, 16, 'ButtonHilight')
    for x, w in ((0,16), (length-16,16), (bar.thumb_top(pos),bar.thumb)):
        draw_scrollbar_face(p, x, y, w, 16)
    for j in range(7):
        width = 4 - abs(j - 3)
        p.fill(9-width, y+4+j, width, 1, 'ButtonText')
        p.fill(length-10, y+4+j, width, 1, 'ButtonText')


DEFAULT_WIDTHS = tuple(width for _,width in COLUMNS)


@dataclass(frozen=True)
class Viewport:
    widths: tuple
    width: int
    height: int
    page: int

    @classmethod
    def calculate(cls, widths, count, row_height):
        # Either scrollbar can consume space that makes the other necessary.
        width, height = 404, 134
        for _ in range(3):
            page = max(1, (height - 17) // row_height)
            width = 388 if count > page else 404
            height = 118 if sum(widths) > width else 134
        return cls(tuple(widths), width, height, page)

    @property
    def right(self):
        return tuple(accumulate(self.widths))

    def divider(self, x, y, offset):
        if 0 <= y < 17 and 0 <= x < self.width:
            for i, right in enumerate(self.right):
                if abs(x + offset - right) <= 3:
                    return i
        return None

    def resized(self, column, width):
        widths = list(self.widths)
        widths[column] = min(4096, max(28 if column == 0 else 12, int(width)))
        return tuple(widths)


class FileReport:
    """Details placement, scrolling and sort order over the same Gtk.ListStore."""

    def __init__(self, view):
        self.view = view
        dialog = view.dialog
        self.height = view.geometry.row_height
        self.x = self.top = 0
        self.resizing = None
        self.hover = False
        self.reflow(getattr(view, 'column_widths', DEFAULT_WIDTHS))
        self.pressed = self.drag = self.repeat = None
        self.column = None
        self.reverse = False
        self.region = RegionalPreferences.load()
        catalog = {}
        if dialog.store and dialog.folder == dialog.store.default_directory.resolve():
            source = installed_definitions(dialog.theme_parent.assets)
            catalog = {name+'.theme': source.get(name) for name in dialog.store.builtins}
        self.info = {r[1]: metadata(r, catalog) for r in dialog.files}
        self.cells = {path: item.fields(self.region) for path, item in self.info.items()}
        self.margin = set()
        self.expose_margin()

    def reflow(self, widths):
        self.viewport = Viewport.calculate(widths, len(self.view.labels), self.height)
        self.view.column_widths = self.viewport.widths
        self.width = self.viewport.width
        self.page = self.viewport.page
        self.bottom = self.viewport.height
        self.horizontal = VerticalScrollbar.for_page(self.width, max(0, sum(widths)-self.width), self.width)
        self.vertical = VerticalScrollbar.for_page(self.bottom, max(0, len(self.view.labels)-self.page), self.page)
        self.x = min(self.x, self.horizontal.maximum)
        self.top = min(self.top, self.vertical.maximum)

    def resize(self, column, width):
        prev = self.viewport
        self.reflow(self.viewport.resized(column, width))
        # The partial row below the last whole entry keeps the previously
        # painted edge until the scrollbars change or a full repaint occurs.
        if self.bottom != prev.height or self.width != prev.width:
            self.margin.clear()
        else:
            self.margin = {(x,y) for x,y in self.margin if y>=self.page*self.height}
        self.view.queue_draw()

    def autofit(self, column):
        font = self.view.font_for_items
        minimum = self.view.font.width(COLUMNS[column][0]) + 12
        if column:
            widths = (font.width(row[column-1]) + 12 for row in self.cells.values())
        else:
            widths = (font.width(title) + 24 for title in self.view.labels)
        self.resize(column, max(minimum, max(widths, default=0)))

    def cursor(self, over):
        if over == self.hover:
            return
        win = self.view.get_window()
        if win and not win.is_destroyed():
            shell = self.view.dialog.theme_parent.shell
            win.set_cursor(shell.cursor_for('size3') if over else None)
        self.hover = over

    def cancel_resize(self):
        if self.resizing is None:
            return False
        self.resizing = None
        self.cursor(False)
        self.view.queue_draw()
        return True

    def expose_margin(self, partial=False):
        # On the measured Plus 8-bit ListView, Modified text extends up to
        # six pixels over the scrollbar. Limit retained ink to that strip.
        if not self.vertical.maximum or self.viewport.widths != DEFAULT_WIDTHS:
            return
        h = self.height
        font = self.view.font_for_items
        first = self.page if partial else 0
        for n in range(first, self.page + 1):
            i = self.top + n
            if i >= len(self.view.labels):
                break
            stamp = self.cells[self.view.dialog.files[i][1]][2]
            x = 306-self.x-self.width
            y = n*h+(h-font.height)//2
            for c in stamp:
                advance, glyph = font.glyph(c)
                self.margin.update((x+a,y+b) for a,b in glyph
                                   if 0 <= x+a < 6 and 0 <= y+b < 101)
                x += advance
                if x >= 6:
                    break

    def sort(self, column):
        view = self.view
        model = view.dialog.files
        if not view.labels:
            return
        self.reverse = self.column == column and not self.reverse
        self.column = column
        focus = model[view.active][1]
        order = sorted(self.info, key=lambda path: self.info[path].key(column), reverse=self.reverse)
        ranks = {path:i for i,path in enumerate(order)}

        def compare(model, a, b, data):
            return ranks.get(model.get_value(a,1),-1) - ranks.get(model.get_value(b,1),-1)

        model.set_sort_func(1, compare, None)
        model.set_sort_column_id(1, Gtk.SortType.ASCENDING)
        view.layout()
        view.active = ranks[focus]
        self.expose_margin()
        view.describe()
        view.queue_draw()

    def index(self, x, y):
        if not 2 <= x + self.x < self.viewport.widths[0] or not 17 <= y < self.bottom:
            return None
        i = self.top + (int(y)-17)//self.height
        if i >= len(self.view.labels):
            return None
        advance = self.view.font_for_items.width(self.view.labels[i])
        return i if x + self.x < min(self.viewport.widths[0], 22 + advance) else None

    def reveal(self, i):
        self.top = min(i, max(self.top, i-self.page+1))
        self.top = max(0, min(self.top, self.vertical.maximum))

    def navigate(self, name):
        view = self.view
        i = view.active
        if name in ('Page_Up','Page_Down'):
            if name == 'Page_Up':
                target = self.top if i > self.top else i-self.page+1
            else:
                last = self.top+self.page-1
                target = last if i < last else i+self.page-1
            view.choose(target)
            return True
        if name in ('Left','Right'):
            self.scroll(False, self.x + (6 if name=='Right' else -6))
            return True
        if name == 'Escape' and any(v is not None for v in (self.repeat,self.drag,self.pressed)):
            if self.drag:
                self.scroll(self.drag[0], self.drag[2])
            self.end()
            return True
        return False

    def scroll(self, vertical, value):
        if vertical:
            self.top = min(self.vertical.maximum, max(0, value))
            self.margin.clear()
        else:
            previous = self.x
            self.x = min(self.horizontal.maximum, max(0, value))
            if self.x > previous:
                self.expose_margin(partial=True)
        self.view.queue_draw()

    def column_at(self, x, y):
        if 0 <= y < 17 and 0 <= x < self.width:
            for i, right in enumerate(self.viewport.right):
                if x+self.x < right:
                    return i
        return None

    def press(self, event):
        x, y = event.x, event.y
        divider = self.viewport.divider(x, y, self.x)
        if divider is not None and event.button == 1:
            self.end()
            if event.type == Gdk.EventType.DOUBLE_BUTTON_PRESS:
                self.autofit(divider)
                self.view.grab_focus()
            else:
                self.resizing = divider, int(x), self.viewport.widths[divider], int(x)
                self.cursor(True)
                self.view.queue_draw()
            return True
        if y >= self.bottom and x >= self.width:
            return True
        if y < 17 and x < self.width:
            if event.button == 1:
                self.pressed = self.column_at(x,y)
                self.view.queue_draw()
            return True
        if y < self.bottom and x < self.width:
            return False
        if event.button != 1 or event.type != Gdk.EventType.BUTTON_PRESS:
            return True
        self.end()
        vertical = x >= self.width
        self.pointer = (x,y)
        bar, pos, point, line, page = ((self.vertical,self.top,y,1,self.page) if vertical
                                       else (self.horizontal,self.x,x,6,self.width))
        thumb = bar.thumb_top(pos)
        if thumb <= point < thumb+bar.thumb:
            self.drag = vertical, point-thumb, pos
            return True

        def step(coord):
            start = bar.thumb_top(self.top if vertical else self.x)
            if coord < 16: return -line
            if coord >= bar.height-16: return line
            if coord < start: return -page
            if coord >= start+bar.thumb: return page
            return 0

        amount = step(point)
        self.scroll(vertical, pos+amount)

        def again():
            x,y = self.pointer
            inside = (self.width <= x < 404 and 0 <= y < self.bottom if vertical
                      else 0 <= x < self.width and self.bottom <= y < 134)
            if inside and step(y if vertical else x) == amount:
                self.scroll(vertical, (self.top if vertical else self.x)+amount)
            return True

        def begin():
            self.repeat = GLib.timeout_add(75,again)
            again()
            return False
        self.repeat = GLib.timeout_add(400,begin)
        return True

    def motion(self, event):
        self.pointer = event.x, event.y
        if self.resizing is not None:
            i, start, width, _ = self.resizing
            self.resizing = i, start, width, int(event.x)
            self.resize(i, width + int(event.x) - start)
            return True
        self.cursor(self.viewport.divider(event.x,event.y,self.x) is not None)
        if self.drag is None:
            return False
        vertical, delta, _ = self.drag
        coord, bar = (event.y,self.vertical) if vertical else (event.x,self.horizontal)
        self.scroll(vertical, bar.value_at(int(coord-delta)))
        return True

    def end(self, event=None):
        self.cursor(False)
        if self.resizing is not None:
            i, start, width, _ = self.resizing
            self.resizing = None
            if event and event.type == Gdk.EventType.BUTTON_RELEASE and event.button == 1:
                self.resize(i, width + int(event.x) - start)
                self.view.grab_focus()
            else:
                self.resize(i, width)
            self.view.queue_draw()
        if self.repeat is not None:
            GLib.source_remove(self.repeat)
            self.repeat = None
        self.drag = None
        if self.pressed is not None:
            column = self.pressed
            self.pressed = None
            if (event and event.type == Gdk.EventType.BUTTON_RELEASE and
                    event.button == 1 and self.column_at(event.x,event.y) == column):
                self.sort(column)
            self.view.queue_draw()

    def paint(self, p):
        v = self.view
        ctx = p.cr
        font = v.font_for_items
        p.fill(0, 0, 404, 134, 'ButtonFace')
        p.fill(0, 17, self.width, self.bottom-17, 'Window')
        ctx.save()
        ctx.rectangle(0, 0, self.width, self.bottom)
        ctx.clip()
        x = -self.x
        for j,(label,_) in enumerate(COLUMNS):
            width = self.viewport.widths[j]
            down = self.pressed == j
            p.bevel(x, 0, width, 17, sunken=down)
            left = width-6-v.font.width(label) if j==1 else 6
            ctx.save()
            ctx.rectangle(x+2, 1, width-4, 14)
            ctx.clip()
            p.text(label, x+left+down, 2+down, 'ButtonText')
            ctx.restore()
            x += width
        if x < self.width:
            p.bevel(x, 0, self.width-x+3, 17)
        for i in range(self.top,min(self.top+self.page+1,len(v.labels))):
            x = -self.x
            y = 17 + self.height*(i-self.top)
            title = fit(font, v.labels[i], self.viewport.widths[0]-22)
            v.paint_item(p, i, x+2, y, title, self.viewport.widths[0]-2)
            cells = self.cells[v.dialog.files[i][1]]
            text_y = y + (self.height-font.height)//2
            for j,cell in enumerate(cells):
                left, width = self.viewport.right[j], self.viewport.widths[j+1]
                x0 = x+left
                ctx.save()
                ctx.rectangle(x0, y, width, self.height)
                ctx.clip()
                dx = width-6-font.width(cell) if j==0 else 6
                p.text(cell, x0+dx, text_y, 'WindowText', role='icon')
                ctx.restore()
        ctx.restore()
        if self.horizontal.maximum:
            horizontal(p, self.horizontal, self.x, self.bottom)
        if self.vertical.maximum:
            self.vertical.draw(p,self.width,0,self.top,track='window')
            p.source('WindowText')
            for x,y in self.margin:
                ctx.rectangle(self.width+x,17+y,1,1)
            ctx.fill()
