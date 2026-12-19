"""Opt-in column-major list and single-line filename presentation for Plus file dialogs."""
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
import time

from gi.repository import Gtk, Gdk, GLib, Atk
from win95lx.shell.widgets import Painter
from win95lx.shell.scrollbar import VerticalScrollbar
from win95lx.apps.file_report import FileReport, horizontal
from win95lx.shell.command_button import outline
from win95lx.shell.text_entry import SingleLineEdit
from win95lx.control_panel.theme_appearance import DEFAULT_COLORS, appearance


@dataclass(frozen=True)
class FileColumns:
    count: int
    longest: int
    width: int = 404
    height: int = 134
    row_height: int = 17

    @property
    def step(self):
        return min(self.width, max(28, self.longest + 28))

    @property
    def page(self):
        return max(1, self.width // self.step)

    @property
    def rows(self):
        # The measured List control reserves space before deciding whether
        # horizontal scrolling is necessary. A 13th item starts column 3.
        with_bar = max(1, (self.height - 16) // self.row_height)
        if self.count > self.page * with_bar:
            return with_bar
        return max(1, self.height // self.row_height)

    @property
    def maximum(self):
        return max(0, (self.count+self.rows-1)//self.rows-self.page)

    @property
    def bar(self):
        return VerticalScrollbar.for_page(self.width,self.maximum,self.page)

    def index(self, x, y, first):
        if not (0 <= x < self.width and 0 <= y < self.row_height * self.rows):
            return None
        i = (int(x) // self.step + first) * self.rows + int(y) // self.row_height
        return i if i < self.count else None

    def visible(self, first):
        end = first + (self.width + self.step - 1) // self.step
        for i in range(first * self.rows, min(self.count, end * self.rows)):
            yield (i, (i // self.rows - first) * self.step, i % self.rows * self.row_height)

    def reveal(self, i, first):
        col = i // self.rows
        return min(self.maximum, max(0, min(col, max(first, col - self.page + 1))))


def label(row):
    name = row[0]
    return name[:-6] if not row[2] and name.lower().endswith('.theme') else name


class FileColumnList(Gtk.DrawingArea):
    """Render the shared file model without duplicating filesystem or selection state."""
    def __init__(self, dialog, font):
        super().__init__()
        self.dialog = dialog
        self.report = None
        self.font = font
        self.active = self.offset = 0
        self.drag = self.repeat = None
        self.prefix = ''
        self.typed = 0.
        self.set_size_request(404,134)
        self.set_can_focus(True)
        self.get_accessible().set_role(Atk.Role.LIST)
        self.add_events(Gdk.EventMask.LEAVE_NOTIFY_MASK | Gdk.EventMask.ENTER_NOTIFY_MASK
                        | Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.BUTTON_RELEASE_MASK
                        | Gdk.EventMask.POINTER_MOTION_MASK | Gdk.EventMask.SCROLL_MASK)
        self.connect('draw',self.paint)
        self.connect('enter-notify-event',self.enter)
        self.connect('leave-notify-event',self.leave)
        self.connect('button-press-event',self.press)
        self.connect('button-release-event',self.end)
        self.connect('motion-notify-event',self.motion)
        self.connect('scroll-event',self.wheel)
        for event in ('grab-broken-event','unmap','destroy'):
            self.connect(event,self.end)
        self.connect('notify::has-focus',lambda *_: self.queue_draw())
        self.reload()

    def reload(self):
        self.end()
        self.layout()
        self.offset = self.active = 0
        self.prefix = ''
        self.report = FileReport(self) if self.dialog.details else None
        self.initial_layout = (self.geometry, tuple(self.labels))
        self.describe()
        self.queue_draw()

    def layout(self):
        self.font_for_items=appearance.font('icon',self.font)
        self.labels = [label(row) for row in self.dialog.files]
        self.geometry = FileColumns(len(self.labels),max((self.font_for_items.width(s) for s in self.labels),default=0),
                                    row_height=max(17,self.font_for_items.height+1))
        icons = {}
        self.images = []
        for row in self.dialog.files:
            icon = row[3]
            if icon is not None and icon not in icons:
                icons[icon] = Gdk.cairo_surface_create_from_pixbuf(icon, 1, None)
            self.images.append(icons.get(icon))

    def describe(self):
        n=len(self.labels)
        self.get_accessible().set_name('Files, '+(f'{self.labels[self.active]}, {self.active+1} of {n}' if n else 'empty'))

    def get_selection(self):
        return self.dialog.view.get_selection()

    def get_path_at_pos(self, x, y):
        index = self.report.index(x, y) if self.report else self.geometry.index(x, y, self.offset)
        return None if index is None else (Gtk.TreePath.new_from_indices([index]), None, 0, 0)

    def choose(self, index, *, refresh_name=True):
        if not self.labels:return
        self.active = min(len(self.labels)-1,max(0,index))
        if self.report:self.report.reveal(self.active)
        else:self.offset=self.geometry.reveal(self.active,self.offset)
        path = Gtk.TreePath.new_from_indices([self.active])
        selection = self.get_selection()
        if selection.path_is_selected(path):
            # Clicking the same file after editing its name is still a choice.
            if refresh_name:
                self.dialog.select_file(selection)
        else:
            selection.select_path(path)
        self.describe()
        self.queue_draw()

    def activate(self):
        if self.labels:
            path = Gtk.TreePath.new_from_indices([self.active])
            if self.get_selection().path_is_selected(path):
                self.dialog.activate_row(self.dialog.view, path, None)

    def navigate(self,event):
        name=Gdk.keyval_name(event.keyval)
        g=self.geometry
        if self.report and self.report.navigate(name):return True
        if name=='Escape' and (self.drag is not None or self.repeat is not None):
            if self.drag is not None:self.scroll(self.drag[1])
            self.end();return True
        if name in ('Return','KP_Enter'):
            self.activate();return True
        if name=='BackSpace':
            if self.dialog.folder is not None:
                self.dialog.change_folder(self.dialog.folder.parent)
            return True
        if name in ('F2','Delete'):
            self.dialog.edit_entry('rename' if name=='F2' else 'trash');return True
        i=self.active
        targets={'Home':0,'End':g.count-1,'Down':i+1,'Up':i-1,'Left':i-g.rows,'Right':i+g.rows,
                 'Page_Down':i+g.page*g.rows,'Page_Up':i-g.page*g.rows,'space':i}
        if name in targets:
            self.choose(targets[name]);self.prefix='';return True
        if event.state & (Gdk.ModifierType.CONTROL_MASK | Gdk.ModifierType.MOD1_MASK):return False
        char=chr(Gdk.keyval_to_unicode(event.keyval))
        if not char.isprintable():return False
        now=time.monotonic()
        prefix=(self.prefix if now-self.typed<1 else '')+char.casefold()
        self.typed=now
        if len(set(prefix))==1:prefix=prefix[:1]
        self.prefix=prefix
        for k in range(g.count):
            j=(i+k+int(len(prefix)==1))%g.count
            if self.labels[j].casefold().startswith(prefix):self.choose(j);break
        return True

    def scroll(self, value):
        self.offset = min(self.geometry.maximum, max(0, value))
        self.queue_draw()

    def wheel(self, widget, event):
        if event.direction in (Gdk.ScrollDirection.UP, Gdk.ScrollDirection.LEFT):
            if self.report:self.report.scroll(True,self.report.top-1)
            else:self.scroll(self.offset - 1)
        elif event.direction in (Gdk.ScrollDirection.DOWN, Gdk.ScrollDirection.RIGHT):
            if self.report:self.report.scroll(True,self.report.top+1)
            else:self.scroll(self.offset + 1)
        else:
            return False
        return True

    def press(self,widget,event):
        g=self.geometry
        if event.button not in (1,3):return False
        if self.report and self.report.press(event):return True
        if not self.report and g.maximum and event.y>=g.height-16:
            if event.button!=1 or event.type!=Gdk.EventType.BUTTON_PRESS:return True
            self.end()
            self.pointer=(event.x,event.y)
            bar=g.bar;left=bar.thumb_top(self.offset)
            if left<=event.x<left+bar.thumb:
                self.drag=(event.x-left,self.offset)
            else:
                step=-1 if event.x<16 else 1 if event.x>=g.width-16 else -g.page if event.x<left else g.page
                self.scroll(self.offset+step)
                origin=event.x
                def again():
                    x,y = self.pointer
                    if g.height-16 <= y < g.height and 0 <= x < g.width:
                        thumb = bar.thumb_top(self.offset)
                        if ((origin < 16 and x < 16) or
                                (origin >= g.width-16 and x >= g.width-16) or
                                (16 <= origin < left and 16 <= x < thumb) or
                                (left+bar.thumb <= origin < g.width-16 and
                                 thumb+bar.thumb <= x < g.width-16)):
                            self.scroll(self.offset+step)
                    return True
                def begin():
                    self.repeat=GLib.timeout_add(75,again)
                    again()
                    return False
                self.repeat=GLib.timeout_add(400,begin)
            return True
        self.grab_focus()
        index=self.report.index(event.x,event.y) if self.report else g.index(event.x,event.y,self.offset)
        if index is None:
            self.get_selection().unselect_all()
            self.queue_draw()
            return True
        self.choose(index)
        if event.button==3:return self.dialog.list_context(self,event)
        if event.type==Gdk.EventType.DOUBLE_BUTTON_PRESS:self.activate()
        return True

    def enter(self, widget, event):
        if self.report and self.report.resizing is None:
            # Crossing the left window boundary first displays the prior
            # arrow. Press handling still tests the current coordinates.
            if event.x < 1:
                self.report.last_header_point = (0, int(event.y))
            else:
                self.report.update_grip(event.x, event.y)
        return False

    def leave(self, widget, event):
        if self.report and self.report.resizing is None:
            self.report.last_header_point = None
            self.report.cursor(False)
        return False

    def motion(self, widget, event):
        if self.report:return self.report.motion(event)
        self.pointer = (event.x, event.y)
        if self.drag is None:
            return False
        self.scroll(self.geometry.bar.value_at(int(event.x - self.drag[0])))
        return True

    def end(self, widget=None, event=None):
        if self.report:self.report.end(event)
        if self.repeat is not None:
            GLib.source_remove(self.repeat)
            self.repeat = None
        self.drag = None
        return False

    def lip(self,p):
        # The original first List layout exposes six pixels of its last label
        # across the right bevel. A scroll repaints only the list client.
        g,labels=self.initial_layout
        if g.step*g.page>=g.width:return
        p.cr.save()
        # Creating the header repaints the outer two bevel pixels.
        if self.report:
            p.cr.rectangle(417,57,4,17)
            p.cr.rectangle(415,74,6,g.height-17-16*bool(g.maximum))
        else:
            p.cr.rectangle(415,57,6,g.height-16*bool(g.maximum))
        p.cr.clip()
        for i,x,y in g.visible(0):
            if x+g.step>g.width:
                for name in (labels[i],) if self.report else (labels[i],self.labels[i]):
                    p.text(name,11+x+18,57+y+(g.row_height-self.font_for_items.height)//2,'WindowText',role='icon')
        p.cr.restore()

    def paint_item(self, p, i, x, y, title, available):
        ctx=p.cr
        g=self.geometry
        selected=self.has_focus() and self.get_selection().path_is_selected(Gtk.TreePath.new_from_indices([i]))
        image=self.images[i]
        if image is not None:
            if selected:p.selected_image(image,x,y,phase=0)
            else:p.image(image,x,y)
        span=min(available-16,self.font_for_items.width(self.labels[i])+(8 if self.report else 4))
        rect=x+16,y,span,g.row_height
        ctx.save();ctx.rectangle(*rect);ctx.clip()
        if selected:p.fill(*rect,'Hilight')
        p.text(title,x+18,y+(g.row_height-self.font_for_items.height)//2,
               'HilightText' if selected else 'WindowText',role='icon')
        if self.has_focus() and i==self.active:
            color='HilightText' if selected else 'WindowText'
            # Qualified only on the stock Plus 8-bit DC. Other palettes
            # retain readable semantic focus, pending native ROP evidence.
            if selected and appearance.color_state is not None and appearance.values['colors']==DEFAULT_COLORS:
                color=(255,255,0)
            outline(p,rect,color)
        ctx.restore()

    def paint(self,widget,ctx):
        p=Painter(ctx,self.font);g=self.geometry;bar=g.bar
        if self.report:
            self.report.paint(p)
            return True
        height=g.height-16*bool(g.maximum)
        p.fill(0,0,g.width,g.height,'Window')
        ctx.save();ctx.rectangle(0,0,g.width,height);ctx.clip()
        for i,x,y in g.visible(self.offset):
            self.paint_item(p, i, x, y, self.labels[i], g.step)
        ctx.restore()
        if g.maximum:
            horizontal(p, bar, self.offset, height)
        return True


class FileEntry:
    """Keep GtkEntry as the accessible text, clipboard and IME owner."""
    def __init__(self, entry, font):
        self.entry = entry
        self.font = font
        self.first = 0
        self.anchor = None
        self.caret = False
        self.timer = None
        entry.set_max_length(259)
        entry.get_accessible().set_name('File name')
        entry.connect('draw', self.draw)
        entry.connect('button-press-event', self.press)
        entry.connect('button-release-event', self.release)
        entry.connect('motion-notify-event', self.motion)
        entry.connect('notify::has-focus', self.reset)
        entry.connect('notify::cursor-position', self.reset)
        entry.connect('notify::selection-bound', self.reset)
        entry.connect('changed', self.reset)
        entry.connect('grab-broken-event', self.release)
        entry.connect('unmap', self.stop)
        entry.connect('destroy', self.stop)

    def stop(self, *_):
        if self.timer is not None:
            GLib.source_remove(self.timer)
            self.timer = None
        self.anchor = None
        self.caret = False

    def reset(self, *_):
        if self.timer is not None:
            GLib.source_remove(self.timer)
            self.timer = None
        self.caret = self.entry.has_focus()
        if self.caret:

            def blink():
                self.caret = not self.caret
                self.entry.queue_draw()
                return True
            self.timer = GLib.timeout_add(500, blink)
        else:
            self.anchor = None
        self.entry.queue_draw()

    def model(self):
        e = self.entry
        return SingleLineEdit(e.get_text(), e.get_position(), e.props.selection_bound, limit=259)

    def key(self, event):
        name = Gdk.keyval_name(event.keyval)
        ctrl = bool(event.state & Gdk.ModifierType.CONTROL_MASK)
        if name in ('Left', 'Right', 'Home', 'End') or (ctrl and name and (name.lower() == 'a')):
            model = self.model()
            model.key(name, ctrl=ctrl, shift=bool(event.state & Gdk.ModifierType.SHIFT_MASK))
            self.entry.select_region(model.anchor, model.cursor)
            self.reset()
            return True
        return False

    def advances(self):
        values = [0]
        for c in self.entry.get_text():
            values.append(values[-1] + self.font.glyph(c)[0])
        return values

    def index(self,x):
        advances=self.advances()
        x=x-1+advances[min(self.first,len(advances)-1)]
        j=bisect_left(advances,x)
        return max(0,min(len(advances)-1,j-int(j>0 and (j==len(advances) or x-advances[j-1]<advances[j]-x))))

    def press(self, entry, event):
        if event.button != 1:
            return False
        shift = bool(event.state & Gdk.ModifierType.SHIFT_MASK) and entry.has_focus()
        entry.grab_focus()
        i = self.index(event.x)
        self.anchor = entry.props.selection_bound if shift else i
        if event.type == Gdk.EventType.DOUBLE_BUTTON_PRESS:
            m = self.model()
            m.cursor = min(len(m.text), i + 1)
            lo = m.word_boundary(-1)
            m.cursor = lo
            entry.select_region(lo, m.word_boundary(1))
            self.anchor = None
        else:
            entry.select_region(self.anchor, i)
        self.reset()
        return True

    def release(self, entry, event):
        self.anchor = None
        return False

    def motion(self, entry, event):
        if self.anchor is None:
            return False
        entry.select_region(self.anchor, self.index(event.x))
        return True

    def draw(self, widget, ctx):
        p = Painter(ctx, self.font)
        m = self.model()
        adv = self.advances()
        self.first = min(self.first, m.cursor)
        if adv[m.cursor] - adv[self.first] > 226:
            self.first = bisect_left(adv, adv[m.cursor] - 226)
        if adv[-1] <= 226:
            self.first = 0
        left = adv[self.first]
        end = bisect_right(adv, left + 227) - 1
        p.fill(0, 0, 229, 16, 'Window')
        ctx.save()
        ctx.rectangle(1, 1, 227, 13)
        ctx.clip()
        lo, hi = m.selection if widget.has_focus() else (0, 0)
        if hi > lo:
            p.fill(1 + adv[lo] - left, 1, adv[hi] - adv[lo], 13, 'Hilight')
        for i in range(self.first, end):
            p.text(m.text[i], 1 + adv[i] - left, 1, 'HilightText' if lo <= i < hi else 'WindowText')
        if self.caret and widget.has_focus():
            p.fill(1 + adv[m.cursor] - left, 1, 1, 13, 'WindowText')
        ctx.restore()
        return True
