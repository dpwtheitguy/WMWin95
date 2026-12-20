"""Tiny synthetic CUR, ICO, BMP and WAV fixtures; no original asset bytes."""
import struct,io,wave
def dib(size):
 stride=((size+31)//32)*4
 return struct.pack('<IiiHHIIiiII',40,size,size*2,1,1,0,stride*size*2,0,0,0,0)+b'\0\0\0\0\xff\xff\xff\0'+bytes(stride*size*2)
def ico():
 first,second=dib(16),dib(32);offset=38
 return struct.pack('<HHH',0,1,2)+struct.pack('<BBBBHHII',16,16,2,0,1,1,len(first),offset)+struct.pack('<BBBBHHII',32,32,2,0,1,1,len(second),offset+len(first))+first+second
def cur():
 image=dib(32);return struct.pack('<HHH',0,2,1)+struct.pack('<BBBBHHII',32,32,2,0,0,0,len(image),22)+image
def bmp():return b'BM'+struct.pack('<IHHI',58,0,0,54)+struct.pack('<IiiHHIIiiII',40,1,1,1,24,0,4,0,0,0,0)+bytes(4)

def wav():
 stream=io.BytesIO()
 with wave.open(stream,'wb')as file:file.setnchannels(1);file.setsampwidth(2);file.setframerate(8000);file.writeframes(bytes(16))
 return stream.getvalue()
