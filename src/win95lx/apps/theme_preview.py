"""Bounded, role-aware Themes sample drawing, independent of live appearance.

Coordinates are relative to the original Plus 393x333 sample client. Original
art is used only for immutable default icons; semantic chrome is drawn by role.
"""
import cairo
from dataclasses import dataclass,field
from array import array
from types import SimpleNamespace
from pathlib import Path
from win95lx.shell.command_button import draw_command_button
from win95lx.apps.theme_preview_fonts import WholeLabelFont
from win95lx.control_panel.theme_appearance import DEFAULT_COLORS,DEFAULT_FONTS,DEFAULT_METRICS,appearance

def preview_geometry(metrics):
    """Original Plus 0x406500/0x406a29 layout, in exclusive-edge rectangles."""
    c=metrics['caption_height'];m=metrics['menu_height'];border=metrics['border_width']
    fx=fy=2+(border+1);left,top,right,bottom=162,158,387,330
    inactive=(left,top,right-c,bottom-fy-c)
    active=(left+fx,top+1+c+fy,right+fx,bottom+1-c)
    inner=(active[0]+fx,active[1]+fy,active[2]-fx,active[3]-fy)
    menu_top=inner[1]+c+1;menu_bottom=menu_top+m
    message=(inner[0]+4,menu_bottom+int((inner[3]-menu_bottom)/3),inner[0]+int((inner[2]-inner[0])/2)+3*c,bottom-4)
    client=(inner[0]+2,menu_bottom+2,inner[2]-2,inner[3]-2)
    return dict(inactive=inactive,active=active,inner=inner,menu=(active[0]+2,menu_top,active[2]-2,menu_bottom),message=message,client=client)

def preview_icon_layout(height):
    """Original IDC150 area and 0x40a500 font-dependent thirds allocation."""
    area=(15,28,120,231);pad=int(4*height/13)
    gap=int(((area[3]-area[1])-3*(32+height+pad))/3)
    first=area[1]+int(gap/2);step=32+height+pad+gap
    return area,pad,tuple(first+index*step for index in range(3))

@dataclass(frozen=True)
class PreviewOverlay:
    """Exact overlay output and conservative wallpaper occlusion coverage.

    Any nonzero source alpha occludes qualification, including partial coverage.
    The byte buffers are immutable; native storage is prepared once for painting.
    """
    width:int
    height:int
    argb:bytes
    occlusion:bytes
    qualified:object=None
    _buffer:object=field(init=False,repr=False,compare=False)
    _surface:object=field(init=False,repr=False,compare=False)
    def __post_init__(self):
        if self.width<1 or self.height<1 or len(self.argb)!=self.width*self.height*4 or len(self.occlusion)!=self.width*self.height:raise ValueError('Invalid preview overlay geometry.')
        if not isinstance(self.argb,bytes)or not isinstance(self.occlusion,bytes):raise TypeError('Preview overlay buffers must be immutable.')
        buffer=bytearray(self.argb);object.__setattr__(self,'_buffer',buffer)
        object.__setattr__(self,'_surface',cairo.ImageSurface.create_for_data(buffer,cairo.FORMAT_ARGB32,self.width,self.height,self.width*4))
    def paint(self,p,x,y):p.image(self._surface,x,y)

class ThemePreview:
    def __init__(self,assets=None):
        from win95lx.apps.theme_preview_fonts import PreviewFonts
        from win95lx.shell.caption_glyphs import load_caption_glyphs
        self.caption_glyphs=load_caption_glyphs(assets)if assets is not None else {}
        self.images={};self.native_fonts=PreviewFonts(assets);self.available_images=set(path.name for path in Path(assets).glob('theme-icon-*.png'))if assets is not None else set()
    def render_overlay(self,value,baseline,shell,*,palette_context=None):
        from win95lx.shell.widgets import Painter
        surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,393,333)
        qualified=None
        if palette_context is not None:
            from win95lx.assets.qualified_palette import QualifiedCanvas
            qualified=QualifiedCanvas(393,333,bytes(393*333*3))
        self.draw(Painter(cairo.Context(surface),shell.font),0,0,value,baseline,shell,qualified_canvas=qualified,palette_context=palette_context)
        surface.flush();raw=bytes(surface.get_data());pixels=array('I');pixels.frombytes(raw)
        return PreviewOverlay(393,333,raw,bytes(1 if pixel>>24 else 0 for pixel in pixels),qualified.freeze()if qualified is not None else None)
    def draw(self,p,x,y,value,baseline,shell,*,qualified_canvas=None,palette_context=None):
        colors=value.get('colors',DEFAULT_COLORS);fonts=value.get('fonts',DEFAULT_FONTS);metrics=value.get('metrics',DEFAULT_METRICS)
        icons=value.get('icons',{})
        if colors==DEFAULT_COLORS and fonts==DEFAULT_FONTS and metrics==DEFAULT_METRICS and not icons:
            p.image(baseline,x,y);return
        cr=p.cr;cr.save();cr.rectangle(x,y,393,333);cr.clip();cr.translate(x,y)
        p.fill(0,0,393,1,(0,0,0));p.fill(0,0,1,333,(0,0,0))
        # The parent sample border occludes overflowing NOCLIP icon labels.
        cr.rectangle(1,1,392,332);cr.clip()
        from win95lx.assets.qualified_palette import role_operation,stock_system_palette,icon_label_contrast
        icon_dc_palette=stock_system_palette()
        icon_background=tuple(colors['Background'])
        icon_text_color=icon_label_contrast(icon_dc_palette.solid(icon_background,'nearest-default')if palette_context is not None else icon_background)
        def covered_rect(a,b,w,h):
            cx,cy,right,bottom=cr.clip_extents();left=max(a,int(cx));top=max(b,int(cy));right=min(a+w,int(right));bottom=min(b+h,int(bottom));return left,top,max(0,right-left),max(0,bottom-top)
        def clear(a,b,w,h):
            if qualified_canvas is not None:
                a,b,w,h=covered_rect(a,b,w,h)
                if w and h:qualified_canvas.occlude(w,h,b'\xff'*(w*h),a,b)
        def fill(a,b,w,h,role):
            if qualified_canvas is not None:
                rect=covered_rect(a,b,w,h)
                operation=role_operation(role,tuple(colors[role]),palette_context)
                if operation:qualified_canvas.solid(rect,tuple(colors[role]),operation,palette_context)
                else:clear(a,b,w,h)
            p.fill(a,b,w,h,colors[role])
        font_cache={}
        def font_for(role):
            if role not in font_cache:
                font=self.native_fonts.system if role=='sample-system'else self.native_fonts.get(fonts[role])
                if font is not None:font_cache[role]=font;return font
                font=shell.font
                if appearance.font_resolver and role!='sample-system':
                    try:font=appearance.font_resolver(fonts[role],font)or font
                    except ValueError:pass
                font_cache[role]=font
            return font_cache[role]
        def text(label,a,b,role='WindowText',fontrole='message',clip=None):
            cr.save()
            if clip:cr.rectangle(*clip);cr.clip()
            font=font_for(fontrole)
            rgb=colors[role] if isinstance(role,str) else role
            native_label_points=None
            if hasattr(font,'text_points'):
                try:native_label_points=font.text_points(label)
                except ValueError:pass
            def glyph_pixel(gx,gy):
                cr.rectangle(gx,gy,1,1)
                if qualified_canvas is not None and isinstance(role,str) and isinstance(font,WholeLabelFont) and native_label_points is not None:
                    rect=covered_rect(gx,gy,1,1)
                    operation=role_operation(role,tuple(rgb),palette_context)
                    if rect[2]and rect[3] and operation:qualified_canvas.solid(rect,tuple(rgb),operation,palette_context)
                    elif rect[2]and rect[3]:clear(gx,gy,1,1)
                else:clear(gx,gy,1,1)
            cr.set_source_rgb(*(v/255 for v in rgb));cursor=a
            if native_label_points is not None:
                for xx,yy in native_label_points:
                    glyph_pixel(int(a+xx),int(b+yy))
                cursor+=font.width(label)
            else:
                for char in label:
                    width,points=font.glyph(char)
                    for xx,yy in points:
                        glyph_pixel(int(cursor+xx),int(b+yy))
                    cursor+=width
            cr.fill();cr.restore();return cursor-a
        def frame(a,b,w,h,border_role='ButtonFace'):
            fill(a,b,w,h,'ButtonFace')
            for inset,top,bottom in ((0,'ButtonLight','ButtonDkShadow'),(1,'ButtonHilight','ButtonShadow')):
                fill(a+inset,b+inset,w-2*inset,1,top);fill(a+inset,b+inset,1,h-2*inset,top)
                fill(a+inset,b+h-1-inset,w-2*inset,1,bottom);fill(a+w-1-inset,b+inset,1,h-2*inset,bottom)
            # Original406bb0 draws the NCM border ring, then a separate one-
            # pixel ButtonFace ring. Distinct Sports roles expose the boundary.
            if border_role!='ButtonFace':
                band=metrics['border_width']
                fill(a+2,b+2,w-4,band,border_role);fill(a+2,b+2,band,h-4,border_role)
                fill(a+w-2-band,b+2,band,h-4,border_role);fill(a+2,b+h-2-band,w-4,band,border_role)
        def caption(a,b,w,label,active=True,close_only=False):
            height=max(12,min(40,metrics['caption_height']));role='ActiveTitle'if active else'InactiveTitle';fill(a,b,w,height,role)
            bw=height-2;bh=height-4;close_offset=w-height
            buttons=[('close',close_offset)]if close_only else[('minimize',close_offset-2-2*bw),('maximize',close_offset-2-bw),('close',close_offset)]
            text_right=a+buttons[0][1]-2;available=text_right-(a+2);caption_font=font_for('caption')
            if caption_font.width(label)>available:
                prefix=label
                while prefix and caption_font.width(prefix+'...')>available:prefix=prefix[:-1]
                label=prefix+'...'
            text(label,a+2,b+int((height-caption_font.height)/2),'TitleText'if active else'InactiveTitleText','caption',(a,b,max(0,text_right-a),height))
            from win95lx.shell.widgets import Painter,BLACK as LEGACY_BLACK,FACE as LEGACY_FACE
            adapter=SimpleNamespace(cr=cr)
            adapter.fill=lambda left,top,width,high,color:fill(left,top,width,high,'ButtonText'if color==LEGACY_BLACK else'ButtonFace'if color==LEGACY_FACE else color)
            adapter.bevel=lambda left,top,width,high,sunken=False:Painter.bevel(adapter,left,top,width,high,sunken)
            for command,offset in buttons:
                qualified_glyph=Painter.caption_button(adapter,command,a+offset,b+2,width=bw,height=bh,glyph=self.caption_glyphs.get((command,bw,bh)))
                if not qualified_glyph:clear(a+offset,b+2,bw,bh)
            return height
        icon_font=font_for('icon');icon_height=getattr(icon_font,'height',13)
        icon_area,icon_pad_y,icon_positions=preview_icon_layout(icon_height)
        for (role,label),iy in zip((('computer','My Computer'),('network','Network Neighborhood'),('recycle-full','Recycle Bin')),icon_positions):
            pair=icons.get(role)
            image=None
            if pair:
                path=pair['large']
                # Original8bpp LoadIcon selection uses the4-bit variant. The
                # source masks and all Nature opaque pixels independently match.
                if palette_context is not None and str(path).endswith('-32-8.png'):
                    candidate=Path(str(path)[:-5]+'4.png')
                    if candidate.name in self.available_images:path=str(candidate)
                if path not in self.images:
                    try:self.images[path]=cairo.ImageSurface.create_from_png(path)
                    except (OSError,cairo.Error):self.images[path]=None
                image=self.images[path]
            clear(51,iy,32,32)
            if image:p.image(image,51,iy)
            else:
                # Only the fixed original icon pixels; no captured label/chrome.
                cr.save();cr.rectangle(51,iy,32,32);cr.clip();p.image(baseline,0,0);cr.restore()
            font=font_for('icon')
            width=font.width(label);height=getattr(font,'height',13)
            q=int((icon_area[2]-icon_area[0]-width)/2);pad_x=int(3*height/13)
            left=icon_area[0]+q;label_y=iy+32+icon_pad_y
            bg_left=left-pad_x;bg_right=icon_area[2]-q+pad_x
            fill(bg_left,label_y,bg_right-bg_left,height,'Background')
            if qualified_canvas is not None:
                qualified_canvas.solid(covered_rect(bg_left,label_y,bg_right-bg_left,height),icon_background,'nearest-default',icon_dc_palette)
            text_left=bg_left+int((bg_right-bg_left-width)/2)
            text(label,text_left,label_y,icon_text_color,'icon')
        geometry=preview_geometry(metrics)
        def outer(rect,border_role='ButtonFace'):
            a,b,r,d=rect;frame(a,b,r-a,d-b,border_role)
        inactive=geometry['inactive'];active=geometry['active'];inner=geometry['inner']
        fx=inner[0]-active[0];fy=inner[1]-active[1]
        outer(inactive,'InactiveBorder');caption(inactive[0]+fx,inactive[1]+fy,inactive[2]-inactive[0]-2*fx,'Inactive Window',False)
        outer(active,'ActiveBorder');ch=caption(inner[0],inner[1],inner[2]-inner[0],'Active Window')
        menu_left,menu_y,menu_right,menu_bottom=geometry['menu'];menu_height=menu_bottom-menu_y
        fill(menu_left,menu_y,menu_right-menu_left,menu_height,'Menu');item_x=inner[0]
        menu_padding=font_for('menu').width('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')//52
        for label,role in (('Normal','MenuText'),('Disabled','GrayText'),('Selected','HilightText')):
            item_width=font_for('menu').width(label)+2*menu_padding;clip=(item_x,menu_y,item_width,menu_height-1)
            if label=='Selected':fill(item_x,menu_y,item_width,menu_height-1,'Hilight')
            text_y=menu_y+int((menu_height-1-font_for('menu').height)/2)
            if label=='Disabled':text(label,item_x+menu_padding,text_y+1,'ButtonHilight','menu',clip)
            text(label,item_x+menu_padding-1,text_y,role,'menu',clip);item_x+=item_width
        # Native client inset: two sunken bands, no extra spacer strip.
        client_left,content_y,client_right,client_bottom=geometry['client'];client_height=client_bottom-content_y
        fill(client_left-2,content_y-2,client_right-client_left+4,client_height+4,'ButtonShadow')
        fill(client_right+1,content_y-2,1,client_height+4,'ButtonHilight');fill(client_left-2,client_bottom+1,client_right-client_left+4,1,'ButtonHilight')
        fill(client_left-1,content_y-1,client_right-client_left+2,client_height+2,'ButtonDkShadow');fill(client_right,content_y-1,1,client_height+2,'ButtonLight');fill(client_left-1,client_bottom,client_right-client_left+2,1,'ButtonLight')
        fill(client_left,content_y,client_right-client_left,client_height,'Window');text('Window Text',client_left+2,content_y+2,fontrole='sample-system',clip=(client_left,content_y,client_right-client_left,client_height))
        sw=max(8,min(30,metrics['scroll_width']));sx=client_right-sw;fill(sx,content_y,sw,client_height,'Scrollbar')
        from win95lx.shell.scrollbar import draw_scrollbar_face
        from win95lx.shell.widgets import FACE as OLD_FACE,LIGHT as OLD_LIGHT,SHADOW as OLD_SHADOW,BLACK as OLD_BLACK
        scroll_roles={OLD_FACE:'ButtonFace',OLD_LIGHT:'ButtonHilight',OLD_SHADOW:'ButtonShadow',OLD_BLACK:'ButtonDkShadow'}
        scroll_painter=SimpleNamespace(fill=lambda left,top,width,high,color:fill(left,top,width,high,scroll_roles.get(color,color)))
        arrow_widths=(1,3,5,7)if sw==16 else(1,3,5);arrow_top=6 if sw==16 else 5
        for sy,widths in ((content_y,arrow_widths),(client_bottom-sw,tuple(reversed(arrow_widths)))):
            draw_scrollbar_face(scroll_painter,sx,sy,sw,sw,light_outer=True)
            for row,width in enumerate(widths):fill(sx+(sw-width)//2,sy+arrow_top+row,width,1,'ButtonText')
        message=geometry['message'];outer(message);caption(message[0]+3,message[1]+3,message[2]-message[0]-6,'Message Box',close_only=True)
        text('Message Text',message[0]+6,message[1]+ch+6,'WindowText',clip=(message[0]+4,message[1]+ch+4,message[2]-message[0]-7,25))
        # Original source sizes this button from the realized MENU font.
        button_height=8+font_for('menu').height;button_width=3*button_height
        button_x=message[0]+int((message[2]-message[0])/2)-int(button_width/2);button_y=message[3]-6-button_height
        # The shared native BUTTON renderer owns bevels and text centering.
        button_painter=SimpleNamespace(cr=cr,font=font_for('sample-system'),fill=fill,
            # This owner-drawn sample centers its System16 cell normally; the
            # shared USER BUTTON profile places its13px message cell one row up.
            # Native sample origin243,302 therefore needs the measured+1 row.
            text=lambda label,a,b,color,bold=False,role=None:text(label,a,b+1,color,'sample-system'))
        draw_command_button(button_painter,'OK',(button_x,button_y,button_width,button_height),font=font_for('sample-system'))
        cr.restore()
