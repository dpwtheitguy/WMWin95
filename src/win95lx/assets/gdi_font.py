"""Validated original GDI glyph records; no preview labels or screenshot input."""
import struct

class GDIAtlasFont:
    def __init__(self,data,advances=None,*,check_extents=True):
        if not isinstance(data,bytes)or not 160<=len(data)<=65536 or data[:8]!=b'W95GFA1\0':raise ValueError('Invalid original GDI font atlas.')
        if advances is not None and(len(advances)!=95 or any(type(v)is not int or not 0<=v<=128 for v in advances)):raise ValueError('Invalid original GDI advances.')
        self._data=data;position=8
        def take(size):
            nonlocal position
            if size<0 or position+size>len(data):raise ValueError('Truncated original GDI atlas.')
            value=data[position:position+size];position+=size;return value
        def integer():return struct.unpack('<i',take(4))[0]
        self.identity=integer();self.depth=integer();self.dpi=integer();self.os_version=integer()
        if self.dpi!=96 or self.depth not in(8,16,24,32):raise ValueError('Unqualified original font device profile.')
        if integer()!=60:raise ValueError('Unexpected original LOGFONT layout.')
        self.logfont=take(60)
        if integer()!=56:raise ValueError('Unexpected original text metric layout.')
        tm=take(56);self.height,self.ascent,self.descent,self.internal_leading=struct.unpack_from('<4i',tm);self.points=self.height*72/96;self.overhang=struct.unpack_from('<i',tm,32)[0]
        if not 1<=self.height<=128 or not 0<=self.ascent<=self.height:raise ValueError('Invalid original font metrics.')
        length=integer()
        if not 1<=length<=63:raise ValueError('Invalid original font face.')
        self.face=take(length).decode('cp1252');self.glyphs={};self._records={}
        if integer()!=95:raise ValueError('Incomplete original ASCII glyph atlas.')
        for expected in range(32,127):
            code,advance,ox,oy,width,height,size=struct.unpack('<7i',take(28))
            if code!=expected or not 0<=advance<=128 or not-32<=ox<=96 or not-32<=oy<=96 or not 0<=width<=128 or not 0<=height<=128 or size!=((width+7)//8)*height:raise ValueError('Invalid original glyph geometry.')
            mask=take(size)
            self._records[chr(code)]=((advances[code-32]if advances is not None else advance-self.overhang),ox,oy,width,height,mask)
        count=integer()
        if not 0<=count<=32:raise ValueError('Invalid original string extent table.')
        self.extents={};self.extent_mismatches=[]
        for _ in range(count):
            length=integer()
            if not 1<=length<=128:raise ValueError('Invalid original string length.')
            label=take(length).decode('ascii');width,height=integer(),integer()
            if self.width(label)!=width or height!=self.height:
                self.extent_mismatches.append(label)
                if check_extents:raise ValueError('Original whole-string positioning differs: '+str(self.identity)+' '+label)
            self.extents[label]=(width,height)
        if position!=len(data):raise ValueError('Unexpected trailing original glyph data.')
    def glyph(self,char):
        char=char if char in self._records else'?'
        if char not in self.glyphs:
            advance,ox,oy,width,height,mask=self._records[char];stride=(width+7)//8
            self.glyphs[char]=(advance,tuple((ox+x,oy+y)for y in range(height)for x in range(width)if mask[y*stride+x//8]&(128>>(x%8))))
        return self.glyphs[char]
    def width(self,text,bold=False):
        if not bold and text in self.extents:return self.extents[text][0]
        return sum(self._records.get(c,self._records['?'])[0]+int(bold)for c in text)+(self.overhang if text else 0)
