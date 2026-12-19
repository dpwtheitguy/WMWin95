"""Private geometry prototype. Policy is explicit; no GTK, IO, or focus changes."""
from dataclasses import dataclass
from enum import Enum

@dataclass(frozen=True)
class Rect:
    x:int;y:int;width:int;height:int
    def __post_init__(self):
        if any(type(v)is not int for v in(self.x,self.y,self.width,self.height))or self.width<=0 or self.height<=0:raise ValueError('A positive physical-pixel rectangle is required.')
    @classmethod
    def from_ltrb(cls,left,top,right,bottom):return cls(left,top,right-left,bottom-top)

class Policy(Enum):
    WORK_AREA_CENTER='work-area-center'  # documented DS_CENTER semantics
    THEMES_LEGACY_EXTENT_CENTER='themes-legacy-extent-center'  # installed EXE code
    OWNER_RECT_CENTER='owner-rect-center'  # only callers with independent evidence
    OWNER_CLIENT_ORIGIN='owner-client-origin'  # measured Themes Save/Open
    PRESERVE='preserve'  # intentional/cascaded/moved placements

def half_toward_zero(value):return value//2 if value>=0 else-((-value)//2)
def origin(size,*,policy,work_area,owner_rect=None,owner_client=None,current=None):
    if not isinstance(size,tuple)or len(size)!=2 or any(type(v)is not int or v<=0 for v in size):raise ValueError('Actual positive window size is required.')
    if not isinstance(policy,Policy)or not isinstance(work_area,Rect):raise ValueError('Explicit placement policy and work area are required.')
    w,h=size
    if policy in(Policy.WORK_AREA_CENTER,Policy.THEMES_LEGACY_EXTENT_CENTER):
        x,y=half_toward_zero(work_area.width-w),half_toward_zero(work_area.height-h)
        return (x,y)if policy is Policy.THEMES_LEGACY_EXTENT_CENTER else(work_area.x+x,work_area.y+y)
    if policy is Policy.OWNER_RECT_CENTER:
        if not isinstance(owner_rect,Rect):raise ValueError('An actual owner rectangle is required.')
        return owner_rect.x+half_toward_zero(owner_rect.width-w),owner_rect.y+half_toward_zero(owner_rect.height-h)
    if policy is Policy.OWNER_CLIENT_ORIGIN:
        if not isinstance(owner_client,Rect):raise ValueError('The rendered owner client rectangle is required.')
        return owner_client.x,owner_client.y
    if not isinstance(current,Rect):raise ValueError('An explicit current placement is required.')
    return current.x,current.y

class InitialPlacement:
    def __init__(self):self.applied=False
    def prepare(self,*args,**kwargs):
        if self.applied:return None
        result=origin(*args,**kwargs);self.applied=True;return result
