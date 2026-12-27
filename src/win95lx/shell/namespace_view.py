"""Control Panel namespace item views using shared classic controls."""
from win95lx.explorer.namespace_layout import arrange,clipped_hit,position_seed,NAME_COLUMN,DESCRIPTION_COLUMN
from win95lx.shell.scrollbar import VerticalScrollbar
from win95lx.control_panel.theme_appearance import appearance
from win95lx.shell.icon_labels import draw_list_label
from win95lx.explorer.namespace import display_name

def bar(shell,p,win,x,y,length,maximum,value,axis,page):
    if length<32:return
    b=VerticalScrollbar.for_page(length,maximum,max(1,page))
    p.cr.save()
    if axis==0:p.cr.translate(x,y+16);p.cr.rotate(-1.5707963267948966);bx,by=0,0
    else:bx,by=x,y
    b.draw(p,bx,by,value)
    p.cr.restore()
    def hit(offset,size,delta):
        rect=(x+offset,y,size,16) if axis==0 else (x,y+offset,16,size)
        shell.hit(*rect,('namespace-scroll',win,axis,delta))
    hit(0,16,-17);hit(length-16,16,17)
    thumb=b.thumb_top(value)
    rect=(x+thumb,y,b.thumb,16) if axis==0 else (x,y+thumb,16,b.thumb)
    shell.hit(*rect,('namespace-thumb',win,axis,x,y,length,maximum,thumb))
    if thumb>16:hit(16,thumb-16,-page)
    end=thumb+b.thumb
    if end<length-16:hit(end,length-16-end,page)

def draw(shell,p,win,entries,x,y,width,height,*,defaults=None,selection=None,columns=None,details=None,storage_key=None,action_point=None):
    font=appearance.font('icon',p.font)
    active=shell.state.active is win and shell.popup is None and shell.canvas_activation.canvas_active()
    labels=[label for _,label,_ in entries];longest=max((font.width(t) for t in labels),default=0)
    key=(storage_key or 'namespace:'+win.kind,win.namespace_view)
    if getattr(win,'namespace_key',None)!=key:
        win.namespace_key=key;win.namespace_positions=()
        saved=shell.shortcut_icons.position(key[0],'$auto',(0 if win.kind=='computer' else int(win.namespace_auto),0))
        win.namespace_auto=bool(saved[0])
    positions=win.namespace_positions
    if not win.namespace_auto and win.namespace_view in ('large','small'):
        seed=position_seed(len(entries),max(0,width),max(0,height),win.namespace_view,positions,defaults,label_width=longest,font_height=font.height)
        positions=tuple(shell.shortcut_icons.position(key[0]+':'+key[1],label,point) for label,point in zip(labels,seed))
    if defaults is not None and win.namespace_view=='large' and (win.namespace_auto or not positions):positions=defaults
    columns=columns or (('Name',190 if win.ie4 else NAME_COLUMN),('Description',DESCRIPTION_COLUMN))
    layout=arrange(len(entries),max(0,width),max(0,height),win.namespace_view,win.namespace_scroll,
                   auto=win.namespace_auto and (defaults is None or win.namespace_view!='large'),positions=positions,label_width=longest,font_height=font.height,details_width=sum(cw for _,cw in columns))
    win.namespace_layout=layout;win.namespace_positions=layout.positions;win.namespace_scroll=layout.scroll
    vw,vh=layout.viewport;sx,sy=layout.scroll;win.namespace_viewport=(x,y,vw,vh)
    p.cr.save();p.cr.rectangle(x,y,vw,vh);p.cr.clip()
    for i,(ident,label,target) in enumerate(entries):
        dx,dy=layout.positions[i]
        xx,yy=x+dx-sx,y+dy-sy
        selected=active and (label in selection if selection is not None else shell.item_selection in ((win,label),(win,None)))
        focused=active and (win.focus_item==label or (win.focus_item is None and shell.item_selection==(win,label)))
        title=' '+label if win.kind=='computer' and label=='(C:)' else display_name(label)
        point=action_point((dx,dy),layout) if action_point is not None else (dx,dy)
        action=('item',win,target,label,point)
        if win.namespace_view=='large':
            count=len(shell.hits);shell.icon(p,ident,title,xx,yy,action,selected,
                image_offset=-1 if win.kind=='computer' and win.web_view else 0,focused=focused,active=active)
            new=shell.hits[count:];del shell.hits[count:]
            for hx,hy,hw,hh,act in new:
                clipped=clipped_hit((hx,hy,hw,hh),(x,y,vw,vh))
                if clipped:shell.hit(*clipped,act)
        else:
            image=shell.small_images.get(ident)
            if image:
                p.selected_image(image,xx,yy) if selected else p.image(image,xx,yy)
            elif ident in shell.images:
                p.cr.save();p.cr.translate(xx,yy);p.cr.scale(.5,.5);p.image(shell.images[ident],0,0);p.cr.restore()
            if label.casefold().endswith('.desktop')and 30 in shell.small_images:p.image(shell.small_images[30],xx,yy)
            row=layout.cell[1]
            limit=(columns[0][1]-2 if win.namespace_view=='details' else layout.cell[0])-16
            label_rect=draw_list_label(p,title,xx+16,yy,win.namespace_view,limit,row,
                                       selected=selected,focused=focused,active=active)['rect']
            if win.namespace_view=='details':
                values=(getattr(shell,'cpl_descriptions',{}).get(label,''),) if details is None else details.get(label,())
                offset=columns[0][1]
                for (_,cw),value in zip(columns[1:],values):
                    p.cr.save();p.cr.rectangle(x+offset-sx,yy,cw,row);p.cr.clip()
                    p.text(str(value),x+offset+6-sx,yy+(row-font.height)//2,'WindowText',role='icon');p.cr.restore();offset+=cw
            clipped=clipped_hit((xx,yy,16+label_rect[2],row),(x,y+layout.header,vw,max(0,vh-layout.header)))
            if clipped:shell.hit(*clipped,action)
    if layout.header:
        p.fill(x,y,vw,layout.header,'ButtonFace')
        offset=0
        for title,cw in columns:
            p.bevel(x+offset-sx,y,cw,layout.header);p.text(title,x+offset+6-sx,y+2,'ButtonText',role='icon');offset+=cw
    p.cr.restore()
    if layout.vertical:bar(shell,p,win,x+vw,y,vh,max(0,layout.extent[1]-vh),sy,1,vh)
    if layout.horizontal:bar(shell,p,win,x,y+vh,vw,max(0,layout.extent[0]-vw),sx,0,vw)
    if layout.horizontal and layout.vertical:p.fill(x+vw,y+vh,16,16,'ButtonFace')
