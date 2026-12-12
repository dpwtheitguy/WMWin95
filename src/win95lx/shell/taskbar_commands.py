"""Taskbar window commands, independent of painting and GTK input routing."""
from math import sqrt


def participates(window):
    """Transient property sheets explicitly opt out of shell task enumeration."""
    return not (hasattr(window,'get_skip_taskbar_hint') and window.get_skip_taskbar_hint())


def arrange(count,work_area,mode):
    if mode not in ('cascade','horizontal','vertical'):raise ValueError('Unknown arrangement')
    if count<0:raise ValueError('Invalid window count')
    if not count:return []
    x,y,width,height=work_area
    if width<=0 or height<=0:raise ValueError('Empty work area')
    if mode=='cascade':
        step=22;offset=min(8*step,max(0,min(width,height)-1))
        w,h=width-offset,height-offset
        return [(x+((count-1-i)%(offset//step+1))*step,y+((count-1-i)%(offset//step+1))*step,w,h)for i in range(count)]
    columns=max(1,int(sqrt(count)))
    rows=count//columns
    if mode=='vertical' and rows>columns:columns=rows
    result=[]
    base=count//columns;extra=count%columns;cell_width=width//columns
    for column in range(columns):
        cells=base+int(column>=columns-extra);cell_height=height//cells
        for row in range(cells):
            result.append((x+column*cell_width,y+row*cell_height,cell_width,cell_height))
    return result



def context_rows(available,undo=None):
    rows=[('Cascade &Windows',('taskbar-arrange','cascade')if available else None),
          ('Tile Windows &Horizontally',('taskbar-arrange','horizontal')if available else None),
          ('Tile Windows &Vertically',('taskbar-arrange','vertical')if available else None),None,
          ('&Minimize All Windows',('taskbar-minimize',)if available else None)]
    if undo:rows.append(('&Undo '+undo,('taskbar-undo',)))
    rows.extend([None,('P&roperties',('taskbar-properties',))])
    return rows


def needs_undo(label,saved_bounds,saved_minimized,current_bounds,current_minimized):
    if label=='Minimize All':return not saved_minimized and current_minimized
    return saved_bounds!=current_bounds or saved_minimized!=current_minimized
