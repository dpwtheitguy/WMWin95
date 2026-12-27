"""Filesystem adapter for the shared namespace modes and pixel scroll geometry.

Drawing and pointer targets share one layout. File operations remain owned by
Shell/DriveBrowser; this adapter never copies, moves, deletes or opens files.
"""
from datetime import datetime
from math import ceil
from pathlib import Path
from win95lx.explorer.namespace_layout import MODES,arrange,reveal,drag_position

from win95lx.shell.explorer_chrome import pane_y as pane_top

COLUMNS=(('Name',190),('Size',75),('Type',125),('Modified',135))
# Original SHELL.INF DESC_* labels; modern package/Link types are scoped additions.
FILE_TYPES={'.txt':'Text Document','.ini':'Configuration Settings','.inf':'Setup Information',
    '.rtf':'Rich Text File','.exe':'Application','.com':'MS-DOS Application',
    '.bat':'MS-DOS Batch File','.dll':'Application Extension','.sys':'System file',
    '.vxd':'Virtual device driver','.drv':'Device driver','.cpl':'Control Panel extension',
    '.scr':'Screen Saver','.hlp':'Help File','.reg':'Registration Entries',
    '.desktop':'Shortcut','.deb':'Setup Package','.wav':'Wave Sound'}


def storage_key(browser):return 'drive:'+str(browser.view.resolve(browser.directory))

def entries(shell,win):
    browser=shell.browser_for(win)
    result=[]
    for name,directory in browser.entries:
        ident=4 if directory else shell.drive_file_icon(name)
        if name.casefold().endswith('.desktop'):
            try:ident=shell.shortcut_image(browser.view.resolve(browser.directory)/name,ident)
            except (OSError,ValueError):pass
        result.append((ident,name,('drive-entry',win,name,directory)))
    return tuple(result)

def metadata(browser,names=None):
    """Incremental stat cache per navigation/refresh generation.

    ``names=None`` fills all entries for Details. A subset fills only those
    existing names; an empty subset performs no filesystem calls. Raw values
    share the same stat pass in ``browser._details_stat`` for Web View panels.
    Failed stats are cached as None until an explicit refresh permits retry.
    """
    key=(browser.directory,getattr(browser,'generation',0))
    if getattr(browser,'_details_key',None)!=key:
        browser._details_key=key;browser._details={};browser._details_stat={}
        browser._details_entries=dict(browser.entries);browser._details_directory=None
    available=browser._details_entries
    if names is None:requested=available.items()
    else:
        if isinstance(names,(str,Path)):names=(str(names),)
        requested=((name,available[name])for name in dict.fromkeys(names)if name in available)
    for name,directory in requested:
        if name in browser._details:continue
        raw=None;size=modified=''
        try:
            if browser._details_directory is None:
                browser._details_directory=browser.view.resolve(browser.directory)
            info=(browser._details_directory/name).stat()
            raw={'size_bytes':info.st_size,'mtime':info.st_mtime,'mode':info.st_mode,'directory':directory}
            size='' if directory else f'{ceil(info.st_size/1024):,}KB'
            try:modified=datetime.fromtimestamp(info.st_mtime).strftime('%m/%d/%y %I:%M %p')
            except (OSError,OverflowError,ValueError):pass
        except OSError:pass
        suffix=Path(name).suffix[1:].upper()
        kind='File Folder' if directory else FILE_TYPES.get(Path(name).suffix.casefold(),suffix+' File' if suffix else 'File')
        browser._details[name]=(size,kind,modified);browser._details_stat[name]=raw
    return browser._details

def pane(win):
    # Caller can supply a measured alternate pane when toolbar/Web View chrome
    # is present. This is the existing plain Explorer content rectangle.
    return win.x+6,win.y+pane_top(win),max(0,win.width-12),max(0,win.height-pane_top(win)-24)

def draw(shell,p,win,rect=None):
    from win95lx.shell.namespace_view import draw as draw_namespace
    browser=shell.browser_for(win);x,y,width,height=rect or pane(win)
    def action_point(point,layout):
        return x-win.x-6+point[0]-layout.scroll[0],y-win.y-pane_top(win)+point[1]-layout.scroll[1]
    draw_namespace(shell,p,win,entries(shell,win),x,y,width,height,
        selection=browser.selection,columns=COLUMNS,
        details=metadata(browser)if win.namespace_view=='details'else{},
        storage_key=storage_key(browser),action_point=action_point)
    browser.scroll=win.namespace_scroll[1] # Compatibility observation, now pixels.

def switch(win,mode):
    if mode not in MODES:raise ValueError('Unknown namespace view')
    if win.namespace_view==mode:return False # Exclusive radio view, never toggle off.
    win.namespace_view=mode;win.namespace_scroll=(0,0);win.namespace_positions=()
    win.namespace_key=None;win.namespace_layout=None
    return True

def navigate_reset(win):
    win.namespace_scroll=(0,0);win.namespace_positions=();win.namespace_layout=None;win.namespace_key=None

def wheel(win,direction):
    layout=win.namespace_layout
    axis=0 if win.namespace_view=='list' or layout and not layout.vertical else 1
    value=list(win.namespace_scroll);value[axis]+=direction*51;win.namespace_scroll=tuple(value)
    return axis

def select_key(win,browser,name,extend=False):
    """Spatial arrows and reveal use the same positions as pointer hit testing."""
    labels=[label for label,_ in browser.entries];layout=win.namespace_layout
    if not labels or layout is None:return False
    current=labels.index(browser.anchor)if browser.anchor in labels else 0
    if name=='Home':index=0
    elif name=='End':index=len(labels)-1
    elif name in ('Left','Right','Up','Down'):
        x,y=layout.positions[current];axis=0 if name in ('Left','Right')else 1;direction=-1 if name in ('Left','Up')else 1
        candidates=[i for i,pos in enumerate(layout.positions)if(pos[axis]-(x,y)[axis])*direction>0]
        index=min(candidates,key=lambda i:(abs(layout.positions[i][1-axis]-(x,y)[1-axis]),abs(layout.positions[i][axis]-(x,y)[axis])))if candidates else current
    else:return False
    if extend:browser.selection.update(labels[min(current,index):max(current,index)+1])
    else:browser.selection={labels[index]}
    browser.anchor=labels[index];win.focus_item=labels[index];win.namespace_scroll=reveal(layout,index)
    return True

def store_drag(shell,win,label,screen_point,start,pointer):
    if win.namespace_auto or win.namespace_view not in ('large','small'):return False
    browser=shell.browser_for(win);layout=win.namespace_layout
    if layout is None:return False
    vx,vy,_,_=win.namespace_viewport;initial=getattr(shell,'file_drag_initial_scroll',win.namespace_scroll);sx,sy=initial
    original=(win.x+6+screen_point[0]-vx+sx,win.y+pane_top(win)+screen_point[1]-vy+sy)
    point=drag_position(original,start,pointer,initial,win.namespace_scroll,layout.viewport,layout.cell)
    shell.shortcut_icons.move(storage_key(browser)+':'+win.namespace_view,label,point)
    win.namespace_positions=()
    return True

def folder_target_rect(win,action,hit,font):
    """Compact/list/details folder drops use their actual inline hit rectangle."""
    if win.namespace_view!='large':return hit
    from win95lx.shell.drop_geometry import folder_drop_rect
    point=action[4]
    return folder_drop_rect(win.x+6+point[0],win.y+pane_top(win)+point[1],min(72,font.width(action[3])))
