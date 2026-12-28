"""Opt-in role painting of unoccupied native GTK text-control background.

GTK still owns text, selection, caret, focus and input. Only explicit gap fills
get an operation mask; occupied/unknown content stays on the ordinary path.
This is intentionally narrower than qualifying a GTK widget rectangle.
"""
import gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk
from math import ceil,floor
from win95lx.control_panel.paint_gaps import subtract
from win95lx.control_panel.display_preferences import VGA
from win95lx.control_panel.theme_appearance import appearance
from win95lx.shell.widgets import widget_painter


def _enabled(widget):
    state=appearance.color_state
    if state is None or not state.dynamic or 'Window'in state.unqualified:return False
    # Invariant VGA brushes need no correction, even when some unrelated role
    # (for example InfoWindow) makes the global realization dynamic.
    brush=state.brushes['Window']
    if isinstance(brush,tuple)and brush in VGA:return False
    return callable(getattr(widget.get_toplevel(),'win95_register_qualified_region',None))

def _paint(widget,cr,bounds,exclusions):
    if not _enabled(widget):return False
    # Native children/custom ordinary overlays own their complete allocations.
    if isinstance(widget,Gtk.Container):
        for child in widget.get_children():
            if child.get_visible():
                xy=child.translate_coordinates(widget,0,0)
                if xy is not None:exclusions.append((*xy,child.get_allocated_width(),child.get_allocated_height()))
    for rect in subtract(bounds,exclusions):
        # Skip untouched damage and bound mask memory to actual painted gaps.
        x,y,w,h=rect;l,t,r,b=cr.clip_extents()
        left=max(x,ceil(l));top=max(y,ceil(t));right=min(x+w,floor(r));bottom=min(y+h,floor(b))
        if left>=right or top>=bottom:continue
        rect=(left,top,right-left,bottom-top)
        cr.save()
        try:widget_painter(widget,cr,None,bounds=rect).fill(*rect,'Window')
        finally:cr.restore()
    return False


def bind_entry_background(entry):
    """Repaint gaps only in a plain, single-line Entry's native text area."""
    if getattr(entry,'win95_background_bound',False):return
    entry.win95_background_bound=True
    def draw(widget,cr):
        if not _enabled(widget):return False
        # Progress, embedded icons and hidden input require independent layouts.
        if (not widget.get_visibility() or widget.get_progress_fraction()!=0
                or any(widget.get_icon_storage_type(p)!=Gtk.ImageType.EMPTY for p in (Gtk.EntryIconPosition.PRIMARY,Gtk.EntryIconPosition.SECONDARY))):return False
        area=widget.get_text_area();ox,oy=widget.get_layout_offsets()
        ink,logical=widget.get_layout().get_pixel_extents()
        left=min(ink.x,logical.x);top=min(ink.y,logical.y)
        right=max(ink.x+ink.width,logical.x+logical.width)
        bottom=max(ink.y+ink.height,logical.y+logical.height)
        # Reserve the text/selection line and both possible caret edges, even
        # when the current blink phase is off. Painting never resets that clock.
        exclusions=[(ox+left-2,oy+top-1,right-left+5,bottom-top+2)]
        return _paint(widget,cr,(area.x,area.y,area.width,area.height),exclusions)
    entry.connect_after('draw',draw)


def bind_text_background(view):
    """Repaint plain read-only TextView gaps; rich/selected content fails closed."""
    if getattr(view,'win95_background_bound',False):return
    view.win95_background_bound=True
    original=view.get_buffer();plain=[False]
    def revalidate(*_):
        # Content inspection belongs to buffer updates, never warm painting.
        plain[0]='\ufffc'not in original.get_slice(original.get_start_iter(),original.get_end_iter(),True)
    changed=original.connect('changed',revalidate);revalidate()
    view.connect('destroy',lambda *_:original.disconnect(changed)if original.handler_is_connected(changed)else None)
    def draw(widget,cr):
        if not _enabled(widget):return False
        buffer=widget.get_buffer()
        if buffer is not original or not plain[0]:return False
        if widget.get_editable():return False
        selected=buffer.get_selection_bounds()
        selected_lines=(selected[0].get_line(),selected[1].get_line())if selected else None
        # Tag tables may supply arbitrary backgrounds/images, outside this
        # primitive's ownership. The diagnostics details buffers are plain text.
        if buffer.get_tag_table().get_size():return False
        visible=widget.get_visible_rect();_,first=widget.get_iter_at_location(visible.x,visible.y)
        line=first.get_line();holes=[];bottom=visible.y+visible.height
        while line<buffer.get_line_count():
            start=buffer.get_iter_at_line(line);end=start.copy();end.forward_to_line_end()
            a=widget.get_iter_location(start);b=widget.get_iter_location(end)
            if a.y>bottom:break
            # Images/anchors can share a logical line; reserve the full line.
            left=min(a.x,b.x)-2;right=max(a.x+a.width,b.x+b.width)+3
            if a.y!=b.y or selected_lines is not None and selected_lines[0]<=line<=selected_lines[1]:
                left=visible.x;right=visible.x+visible.width
            x,y=widget.buffer_to_window_coords(Gtk.TextWindowType.WIDGET,left,a.y-1)
            holes.append((x,y,right-left,b.y+b.height-a.y+2));line+=1
        border=widget.get_style_context().get_border(widget.get_state_flags())
        return _paint(widget,cr,(border.left,border.top,widget.get_allocated_width()-border.left-border.right,widget.get_allocated_height()-border.top-border.bottom),holes)
    view.connect_after('draw',draw)
