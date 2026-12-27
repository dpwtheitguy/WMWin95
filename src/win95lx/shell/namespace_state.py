"""Namespace view commands; persistence happens on commands, never painting."""
from win95lx.shell.desktop_icons import write_positions

def entries(shell,win):
    if win.kind=='drive':
        from win95lx.shell.file_view import entries as file_entries
        return file_entries(shell,win)
    if win.kind=='control':return shell.control_panel_entries()
    if win.kind=='printers':return shell.printer_namespace().entries()
    if win.kind=='computer':return ((9,'(C:)','drive'),(36,'Control Panel','control'))
    raise ValueError('Not a namespace folder.')

def set_auto(win,items,store,enabled,*,root=None):
    """Turning Auto Arrange off retains the currently arranged positions."""
    root=root or 'namespace:'+win.kind
    candidate=dict(store.positions)
    candidate[store.key(root,'$auto')]=(int(enabled),0)
    if not enabled and win.namespace_view in ('large','small'):
        for (_,label,_),point in zip(items,win.namespace_positions):
            candidate[store.key(root+':'+win.namespace_view,label)]=point
    write_positions(store.path,candidate)
    store.positions=candidate
    win.namespace_auto=enabled
    if enabled:win.namespace_positions=()

def refresh(shell,win):
    if win.kind=='drive':
        from win95lx.shell.file_view import metadata
        browser=shell.browser_for(win);browser.refresh()
        if win.namespace_view=='details':metadata(browser)
    elif win.kind=='printers':shell.refresh_printers()
    elif win.kind=='control':
        from win95lx.control_panel.catalog import entries as catalog_entries
        shell._cpl_entries=tuple(row for row in catalog_entries()if shell.enhancements.plus or row[2]!='themes')
    if win.kind in ('computer','control','printers'):
        from win95lx.shell.namespace_details import prepare
        prepare(shell,win)
    labels={label for _,label,_ in entries(shell,win)}
    selection=shell.item_selection
    if selection and selection[0]is win and selection[1]is not None and selection[1]not in labels:shell.item_selection=None
    if win.focus_item not in labels:win.focus_item=None
    win.namespace_key=None
    win.namespace_layout=None
    shell.popup=None
