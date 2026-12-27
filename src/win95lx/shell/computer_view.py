"""Interactive IE4 My Computer toolbar, address band and Web View."""
import cairo
from win95lx.control_panel.theme_icons import window_icon
from win95lx.control_panel.catalog import entries as control_entries
from win95lx.shell.explorer_layout import IE4Metrics

BUTTONS=(('back',8,75),('forward',75,144),('up',144,204),
         ('cut',204,262),('copy',262,316),('paste',316,374),
         ('undo',374,435),('delete',435,493),
         ('properties',493,553),('views',553,630))


def surface(shell,name,context=None,width=None):
    key='explorer-'+name
    if key not in shell.images:
        path=shell.assets/(key+'.png')
        if path.is_file():shell.images[key]=cairo.ImageSurface.create_from_png(str(path))
    from win95lx.shell.explorer_colors import surface as color_surface
    return color_surface(shell,name,shell.images.get(key),context=context,width=width)


def geometry(win):
    if win.restored_bounds is not None:
        return win.x-4,win.y-4,win.width+8,win.height+8
    return win.x,win.y,win.width,win.height


def draw(shell,p,win,*,metrics=None):
    x,y,w,h=geometry(win)
    if metrics is None:metrics=IE4Metrics()
    if type(metrics)is not IE4Metrics:raise TypeError('Realized IE4 band metrics are required.')
    bands=metrics.layout(x,y,w,h,toolbar=win.toolbar,address_bar=win.address_bar,classic=not win.ie4)
    left,width=bands.view[0],bands.view[2]
    if 'mouse' not in shell.images and (shell.assets/'mouse-icon.png').exists():shell.images['mouse']=cairo.ImageSurface.create_from_png(str(shell.assets/'mouse-icon.png'))
    computer=win.kind=='computer'
    printers=win.kind=='printers'
    entries=shell.printer_namespace().entries() if printers else ((9,'(C:)','drive'),(36,'Control Panel','control')) if computer else shell.control_panel_entries()
    small_icon='cpl-printers' if printers else 'computer' if computer else 36
    if shell.popup and isinstance(shell.popup[2],tuple) and shell.popup[2]==(win,'File'):
        p.bevel(left+11,y+26,32,19,True)
        p.menu_text('File',left+20,y+30,'MenuText','f')
    top=bands.menu[1]+bands.menu[3]
    if win.toolbar:
        p.fill(left,top,width,bands.toolbar[3],'ButtonFace')
        p.fill(left,top+1,width,1,'ButtonShadow')
        p.fill(left,top+bands.toolbar[3]-1,width,1,'ButtonDkShadow')
        p.cr.save();p.cr.rectangle(left,top,width,bands.toolbar[3]);p.cr.clip()
        grip=surface(shell,'toolbar-grip',p.cr)
        if grip:p.image(grip,left,top)
        for command,start,end in BUTTONS:
            image=surface(shell,('control-toolbar-' if (command=='up' and not computer or command=='back' and win.back_history) else 'toolbar-')+command,p.cr)
            if image:p.image(image,left+start,top)
            if start<width:shell.hit(left+start,top+2,min(end,width)-start,bands.toolbar[3]-4,('explorer-tool',win,command))
        if width>630:
            ending=surface(shell,'toolbar-end',p.cr,width-630)
            if ending:p.image(ending,left+630,top)
        for name,dx,dy in (('toolbar-right',width-2,0),('toolbar-top-right',width-42,0),('toolbar-bottom-right',width-7,bands.toolbar[3]-1)):
            edge=surface(shell,name,p.cr)
            if edge:p.image(edge,left+dx,top+dy)
        p.fill(left+width-41,top+1,1,1,'ButtonHilight')
        # Native toolbar ink paints over the right bevel when a command is
        # partly visible (for example the P in Properties at512px width).
        from win95lx.shell.explorer_colors import foreground
        for command,start,end in BUTTONS:
            if start<width<end:
                name=('control-toolbar-'if(command=='up'and not computer or command=='back'and win.back_history)else'toolbar-')+command
                original=shell.images.get('explorer-'+name)
                if original is not None:
                    ink=foreground(shell,name,original,p.cr)
                    if ink:
                        p.cr.save();p.cr.rectangle(left+width-2,top+3,2,40);p.cr.clip()
                        p.image(ink,left+start,top);p.cr.restore()
        p.cr.restore()
        top+=bands.toolbar[3]
    if win.address_bar:
        # Three independently staged control edges; address text remains live.
        for name,dx in (('address-left',0),('address-right',width-24)):
            image=surface(shell,name,p.cr)
            if image:p.image(image,left+dx,top)
        if width>100:
            middle=surface(shell,'address-middle',p.cr,width-100)
            if middle:p.image(middle,left+76,top)
        # The native My Computer address icon stays stock after Plus theme
        # Icons Apply, including in a new window. Do not bind the desktop icon.
        if not computer:
            p.fill(left+56,top+1,20,17,'Window')
            icon=shell.small_images.get(small_icon)
            if icon:p.image(icon,left+57,top+2)
        label=shell.address_text if shell.address_window is win else win.title
        p.cr.save();p.cr.rectangle(left+76,top+1,width-100,17);p.cr.clip()
        if shell.address_window is win:
            a,b=shell.address_entry.selection
            if a!=b:p.fill(left+76+p.font.width(label[:a]),top+2,p.font.width(label[a:b]),15,'Hilight')
            p.text(label[:a],left+76,top+4,'WindowText')
            p.text(label[a:b],left+76+p.font.width(label[:a]),top+4,'HilightText' if a!=b else 'WindowText')
            p.text(label[b:],left+76+p.font.width(label[:b]),top+4,'WindowText')
            p.fill(left+76+p.font.width(label[:shell.address_entry.cursor]),top+3,1,14,'ButtonDkShadow')
        else:p.text(label,left+76,top+4,'WindowText')
        p.cr.restore()
        shell.hit(left+55,top+1,width-76,18,('explorer-address',win))
        shell.hit(left+width-22,top+1,18,18,('explorer-locations',win))
        top+=bands.address[3]
    bottom=bands.status[1]
    p.bevel(left,top,width,bottom-top,True)
    p.fill(left+1,top+1,width-3,1,'ButtonDkShadow')
    p.fill(left+1,top+1,1,bottom-top-2,'ButtonDkShadow')
    p.fill(left+2,top+2,width-4,bottom-top-4,'Window')
    origin=left+2,top+2
    p.cr.save();p.cr.rectangle(origin[0],origin[1],max(0,width-4),max(0,bottom-top-4));p.cr.clip()
    if win.web_view:
        compact=bottom-top<200
        panel_visible=width-4>=400
        if compact:
            image=surface(shell,'printers-web-heading' if printers else 'web-heading' if computer else 'control-web-heading',context=p.cr)
            if image:
                p.cr.save();p.cr.rectangle(origin[0]+14,origin[1]+4,image.get_width(),23);p.cr.clip()
                p.image(image,origin[0]+14,origin[1]+4);p.cr.restore()
        else:
            for name,dx,dy in (('web-computer',2,2),('web-heading',108,20)):
                image=surface(shell,'printers-'+name if printers else name if computer else 'control-'+name,context=p.cr)
                if image:p.image(image,origin[0]+dx,origin[1]+dy)
            p.fill(origin[0]+84,origin[1]+44,width-88,1,'ButtonDkShadow')
        from win95lx.shell.webview_panel import draw as draw_panel
        if panel_visible:
            if not draw_panel(shell,p,win,left,top,width,bottom-top,panel_top=32 if compact else 88):
                description=surface(shell,'web-description')
                if description:p.image(description,left+20,top+104)
        icon_left=origin[0]+(round((width-4)*.3)+6 if panel_visible else 6)
        icon_top=origin[1]+(34 if compact else 58)
        step=75
    else:
        icon_left,icon_top=origin;step=75
    from win95lx.shell.namespace_view import draw as draw_namespace
    defaults=((step,0),(0,75)) if computer and win.web_view else None
    if win.namespace_view!='large':
        if not win.web_view:icon_left,icon_top=origin
        elif panel_visible:icon_left-=5
    if computer and win.namespace_view=='large' and win.web_view:
        # Native centered selection labels extend two pixels left of the image cell.
        # Reserve that client padding while keeping the measured icon origins.
        icon_left-=2
        defaults=tuple((dx+2,dy) for dx,dy in defaults)
    draw_namespace(shell,p,win,entries,icon_left,icon_top,
                   max(0,left+width-2-icon_left),max(0,bottom-2-icon_top),defaults=defaults,columns=getattr(win,'namespace_columns',None),details=getattr(win,'namespace_details',None))
    if printers and shell.printer_namespace().error:
        p.text('The printing service is unavailable. Choose Refresh to try again.',origin[0]+8,max(origin[1]+4,bottom-18))
    p.cr.restore()
    sy=bands.status[1]+1
    if shell.popup and isinstance(shell.popup[2],tuple) and shell.popup[2]==(win,'File'):
        hints={'shortcut':'Creates shortcuts to the selected items.',
               'close':'Closes this window.', 'computer':'Opens My Computer.',
               'offline':'Works offline without connecting to the Internet.',
               'properties':'Displays the properties of the selected item.'}
        hint=hints.get(shell.drive_menu_highlight,'Contains commands for working with the selected items.')
        p.fill(left,sy-2,width,bands.status[3]+3,'ButtonFace')
        p.fill(left,sy-2,width,1,'ButtonHilight')
        p.text(hint,left+3,sy+3,'ButtonText')
        return
    first=max(120,round(width*.30));last=max(first+60,width-215)
    for a,b in ((0,first),(first+2,last),(last+2,width)):
        p.bevel(left+a,sy,b-a,bands.status[3]-2,True)
    count=len(entries) if shell.item_selection==(win,None) else 1 if shell.item_selection and shell.item_selection[0] is win else 0
    p.text(f'{count} object(s) selected' if count else f'{len(entries)} object(s)',left+3,sy+2,'ButtonText')
    icon=window_icon(shell,small_icon)
    if icon:p.image(icon,left+last+5,sy+1)
    p.text(win.title,left+last+24,sy+2,'ButtonText')
