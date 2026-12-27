"""Namespace-specific Details data; prepare during open/refresh, outside paint."""
import os

def capacity(value):
    if value>=1024**3:return f'{value/1024**3:.2f}GB'
    if value>=1024**2:return f'{value/1024**2:.1f}MB'
    return f'{value//1024:,}KB'

def prepare(shell,win):
    if win.kind=='computer':
        total=free=''
        try:
            info=os.statvfs(shell._drive.view.root);total=capacity(info.f_blocks*info.f_frsize);free=capacity(info.f_bavail*info.f_frsize)
        except OSError:pass
        win.namespace_details={'(C:)':('Local Disk',total,free),'Control Panel':('System Folder','','')}
        win.namespace_columns=(('Name',120),('Type',120),('Total Size',80),('Free Space',80))
    elif win.kind=='control':
        win.namespace_columns=(('Name',190 if win.ie4 else 120),('Description',384))
        win.namespace_details=None
    else:
        win.namespace_columns=None;win.namespace_details=None
