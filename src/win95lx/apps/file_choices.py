"""Dialog-local choices for Desktop Themes, using live filesystem locations."""
from pathlib import Path

from gi.repository import Atk, Gdk, Gtk
from win95lx.apps.popup_events import dismiss_and_replay
from win95lx.control_panel.theme_appearance import DEFAULT_COLORS, appearance
from win95lx.shell.combo_box import ComboBox
from win95lx.shell.scrollbar import VerticalScrollbar
from win95lx.shell.widgets import Painter


def folder_label(dialog, path):
    if dialog.store and path == dialog.store.default_directory.resolve():
        return 'Themes'
    if path == dialog.theme_parent.shell.drive.view.root:
        return 'Local Disk (C:)'
    if path == Path.home():
        return 'Home'
    return path.name or 'File System (/)'


def locations(dialog):
    """Offer the real desktop, Home, drive root and every ancestor."""
    shell = dialog.theme_parent.shell
    current = dialog.folder or Path.home()
    root = shell.drive.view.root
    chain = (*reversed(current.parents), current)
    rows = []
    # Home deliberately filters dot directories. Keep the actual catalog
    # reachable when its hidden ancestors are no longer on the current path.
    places = [shell.desktop_folder, Path.home(), root]
    if dialog.store:
        places.append(dialog.store.default_directory.resolve())
    for place in dict.fromkeys(places):
        if place not in chain and place.is_dir():
            rows.append((folder_label(dialog,place),place,0,4 if place == root else 3))
    for depth, path in enumerate(chain):
        sprite = 1 if path == current else (4 if path in (root,path.parent) else 3)
        rows.append((folder_label(dialog,path), path, min(depth, 7), sprite))
    return rows


class FileChoices(Gtk.DrawingArea):
    """One overlay in the existing modal, with no change of toplevel focus."""
    def __init__(self, dialog, button, rect, folder):
        super().__init__()
        self.dialog = dialog
        self.button = button
        self.rect = rect
        self.folder = folder
        self.rows = locations(dialog) if folder else [
            (f[0], i, 0, None) for i, f in enumerate(dialog.filters)]
        index = len(self.rows)-1 if folder else dialog.type_index
        self.combo = ComboBox(tuple(r[0] for r in self.rows), index)
        self.combo.row_height = 16 if folder else 13
        self.combo.open()
        # A keyboard move previews a location in the field. Mouse hover
        # changes the highlighted row only. Escape honors the field value.
        self.location = index
        self.opening = False
        self.down = None
        self.drag = None
        self.visible_rows = min(len(self.rows), 8 if folder else 1)
        self.maximum = len(self.rows)-self.visible_rows
        self.first = min(self.maximum, index)
        x, y, self.width, height = rect
        self.height = self.visible_rows*self.combo.row_height+2
        self.origin = (x,y+height)
        self.scrollbar = VerticalScrollbar.for_page(self.height-2,self.maximum,self.visible_rows) if self.maximum else None
        self.set_size_request(self.width, self.height)
        self.get_accessible().set_role(Atk.Role.LIST)
        self.add_events(Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.BUTTON_RELEASE_MASK |
                        Gdk.EventMask.POINTER_MOTION_MASK | Gdk.EventMask.SCROLL_MASK)
        self.connect('draw', self.draw_rows)
        self.connect('button-press-event', self.press)
        self.connect('button-release-event', self.release)
        self.connect('motion-notify-event', self.motion)
        self.connect('scroll-event', self.wheel)
        self.connect('grab-broken-event', self.cancel)
        self.connect('unmap', self.cleanup)
        self.connect('destroy', self.cleanup)
        dialog.file_popup = self
        button.grab_focus()
        dialog.fixed.put(self, *self.origin)
        self.select(index)
        self.show()
        self.grab_add()
        dialog.canvas.queue_draw()

    def cleanup(self, *_):
        if self.has_grab():
            self.grab_remove()
        dialog = self.dialog
        self.combo.expanded = False
        self.down = self.drag = None
        self.button = self.dialog = None
        if dialog is not None and dialog.file_popup is self:
            dialog.file_popup = None
            if dialog.get_mapped():
                dialog.canvas.queue_draw()

    def finish(self, commit=False):
        dialog = self.dialog
        if dialog is None:
            return
        value = self.rows[self.combo.value][1]
        self.cleanup()
        self.destroy()
        if commit and dialog.get_mapped():
            if self.folder:
                if value != dialog.folder:
                    dialog.change_folder(value)
            else:
                dialog.type_index = value
                dialog.change_type(dialog)

    def cancel(self, *_):
        self.finish()
        return True

    def select(self, index):
        self.combo.value = max(0,min(len(self.rows)-1,index))
        self.first = max(self.combo.value-self.visible_rows+1,min(self.first,self.combo.value))
        name = self.combo.choices[self.combo.value]
        self.get_accessible().set_name(f'{name}, {self.combo.value+1} of {len(self.rows)}')
        self.queue_draw()

    def preview(self, index):
        self.select(index)
        if self.folder:
            self.location = self.combo.value
            self.dialog.canvas.queue_draw()

    def key(self, event):
        name = Gdk.keyval_name(event.keyval) or ''
        if name in ('Tab','ISO_Left_Tab'):
            owner = self.dialog
            self.finish(True)
            owner.next_field(bool(event.state & Gdk.ModifierType.SHIFT_MASK))
        elif name == 'Escape':
            if self.folder:
                self.combo.value = self.location
            self.finish(self.folder)
        elif name == 'F4' and event.state & Gdk.ModifierType.MOD1_MASK:
            self.finish()
        elif name in ('Return','KP_Enter','space','F4') or (
                name in ('Up','Down') and event.state & Gdk.ModifierType.MOD1_MASK):
            self.finish(True)
        elif name in ('Up','Down','Page_Up','Page_Down','Home','End'):
            n = len(self.rows)
            step = dict(Up=-1,Down=1,Home=-n,End=n,Page_Up=-self.visible_rows,Page_Down=self.visible_rows)
            self.combo.step(step[name])
            self.preview(self.combo.value)
        elif not event.state & (Gdk.ModifierType.MOD1_MASK | Gdk.ModifierType.CONTROL_MASK):
            char = chr(Gdk.keyval_to_unicode(event.keyval))
            if char.isprintable():
                for j in range(1,len(self.rows)+1):
                    i = (self.combo.value+j)%len(self.rows)
                    if self.combo.choices[i].casefold().startswith(char.casefold()):
                        self.preview(i)
                        break
        return True

    def row(self,x,y):
        if not (1 <= x < self.width-1-16*bool(self.scrollbar) and 1 <= y < self.height-1):
            return None
        return self.first + int((y-1)//self.combo.row_height)

    def local(self,event):
        _, left, top = self.get_window().get_origin()
        return event.x_root-left,event.y_root-top

    def press(self, _, event):
        # GTK emits an additional multi-click event for the same physical
        # press. It may already be routed to the just-opened popup.
        if event.type != Gdk.EventType.BUTTON_PRESS:
            return True
        x,y = self.local(event)
        if not (0 <= x < self.width and 0 <= y < self.height):
            # Clicking the originating field toggles it closed. Replaying
            # onto the same button would immediately reopen the list.
            if 0 <= x < self.width and -self.rect[3] <= y < 0:
                return self.cancel()
            return dismiss_and_replay(event,self.cancel)
        if event.button != 1:
            return self.cancel()
        if self.scrollbar and x >= self.width-17:
            bar = self.scrollbar
            thumb = bar.thumb_top(self.first)+1
            if thumb <= y < thumb+bar.thumb:
                self.drag = int(y)-thumb
            else:
                delta = -1 if y<17 else 1 if y>=self.height-17 else self.visible_rows*(-1 if y<thumb else 1)
                self.scroll(delta)
            return True
        self.down = self.row(x,y)
        if self.down is not None:
            self.select(self.down)
        return True

    def release(self, _, event):
        if self.opening:
            self.opening = False
            self.dialog.canvas.queue_draw()
            row = self.row(*self.local(event))
            if row is not None and event.button == 1:
                self.select(row)
                self.finish(True)
        elif self.drag is not None:
            self.drag = None
        elif self.down is not None and event.button == 1:
            i = self.row(*self.local(event))
            if i is not None:
                self.select(i)
            self.finish(i is not None)
        return True

    def motion(self, _, event):
        x,y = self.local(event)
        if self.drag is not None:
            self.first = self.scrollbar.value_at(int(y)-self.drag-1)
            self.queue_draw()
        else:
            i = self.row(x,y)
            if i is not None:
                self.select(i)
        return True

    def scroll(self, delta):
        self.first = min(self.maximum,max(0,self.first+delta))
        self.queue_draw()

    def wheel(self, _, event):
        self.scroll(-1 if event.direction==Gdk.ScrollDirection.UP else 1)
        return True

    def draw_rows(self, _, cr):
        if not self.dialog:
            return True
        p = Painter(cr,self.dialog.native_art[2])
        p.fill(0,0,self.width,self.height,'WindowFrame')
        p.fill(1,1,self.width-2,self.height-2,'Window')
        span = self.width-2-16*bool(self.scrollbar)
        for j in range(self.visible_rows):
            i = self.first+j
            label,_,depth,sprite = self.rows[i]
            rh = self.combo.row_height
            y = j*rh+1
            selected = i == self.combo.value
            cr.save()
            cr.rectangle(1,y,span,rh)
            cr.clip()
            x = (4 if self.folder else 3)+depth*10
            if sprite is not None:
                cr.save()
                cr.rectangle(x,y,16,16)
                cr.clip()
                draw = p.selected_image if selected else p.image
                draw(self.dialog.folder_art,x-sprite*16,y)
                cr.restore()
                x += 20
            if selected:
                left = x-1 if self.folder else 1
                width = p.font.width(label)+2 if self.folder else span
                # Stock Plus 8-bit focus border. Keep other palettes legible.
                ink = 'HilightText'
                if appearance.color_state is not None and appearance.values['colors']==DEFAULT_COLORS:
                    ink = (255,255,0)
                p.fill(left,y,width,rh,ink)
                p.fill(left+1,y+1,width-2,rh-2,'Hilight')
            p.text(label,x,y+(rh-13)//2,'HilightText' if selected else 'WindowText')
            cr.restore()
        if self.scrollbar:
            self.scrollbar.draw(p,self.width-17,1,self.first,track='window')
        return True
