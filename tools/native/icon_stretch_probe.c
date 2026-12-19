#define WINVER 0x0400
#define _WIN32_WINNT 0x0400
#include <windows.h>
void *memset(void *p,int value,unsigned int n){volatile unsigned char *b=p;while(n--)*b++=(unsigned char)value;return p;}
static HWND computer,theme;static char buf[32000];static unsigned used;static int serial;
static void save(const char*path,const char*value){DWORD n;HANDLE f=CreateFileA(path,GENERIC_WRITE,0,0,CREATE_ALWAYS,0,0);if(f==INVALID_HANDLE_VALUE)ExitProcess(8);WriteFile(f,value,lstrlenA(value),&n,0);FlushFileBuffers(f);CloseHandle(f);}
static void fail(const char*s){save("A:\\DONE.JSN",s);ExitProcess(2);}
static BOOL CALLBACK find(HWND w,LPARAM unused){(void)unused;char c[100],t[100];GetClassNameA(w,c,100);GetWindowTextA(w,t,100);if(IsWindowVisible(w)&&!lstrcmpA(c,"CabinetWClass")&&!lstrcmpA(t,"My Computer"))computer=w;return TRUE;}
static BOOL CALLBACK child(HWND w,LPARAM unused){(void)unused;char c[100];RECT r;GetClassNameA(w,c,100);GetWindowRect(w,&r);if(used<30000)used+=wsprintfA(buf+used,"%s{\"class\":\"%s\",\"id\":%d,\"visible\":%d,\"rect\":[%ld,%ld,%ld,%ld]}",serial++?",":"",c,GetDlgCtrlID(w),IsWindowVisible(w),r.left,r.top,r.right-r.left,r.bottom-r.top);return TRUE;}

static void savebytes(const char*path,const void*data,DWORD size){DWORD n;HANDLE f=CreateFileA(path,GENERIC_WRITE,0,0,CREATE_ALWAYS,0,0);if(f==INVALID_HANDLE_VALUE||!WriteFile(f,data,size,&n,0)||n!=size)ExitProcess(12);FlushFileBuffers(f);CloseHandle(f);}
static void exporticon(HICON icon,int width,int flags,COLORREF background,const char*path){
 HDC screen=GetDC(0),mem=CreateCompatibleDC(screen);HBITMAP image=CreateCompatibleBitmap(screen,width,width);HGDIOBJ old=SelectObject(mem,image);RECT rect={0,0,width,width};HBRUSH brush=CreateSolidBrush(background);FillRect(mem,&rect,brush);DeleteObject(brush);
 if(!DrawIconEx(mem,0,0,icon,width,width,0,0,flags))ExitProcess(13);SelectObject(mem,old);
 BITMAPINFO info;ZeroMemory(&info,sizeof(info));info.bmiHeader.biSize=40;info.bmiHeader.biWidth=width;info.bmiHeader.biHeight=width;info.bmiHeader.biPlanes=1;info.bmiHeader.biBitCount=24;DWORD stride=(width*3+3)&~3,size=stride*width;info.bmiHeader.biSizeImage=size;BYTE raw[2000];ZeroMemory(raw,54+size);BITMAPFILEHEADER*head=(BITMAPFILEHEADER*)raw;head->bfType=0x4d42;head->bfSize=54+size;head->bfOffBits=54;for(int n=0;n<40;n++)raw[14+n]=((BYTE*)&info.bmiHeader)[n];if(GetDIBits(screen,image,0,width,raw+54,&info,DIB_RGB_COLORS)!=width)ExitProcess(14);savebytes(path,raw,54+size);DeleteObject(image);DeleteDC(mem);ReleaseDC(0,screen);
}

static void exportsynthetic(void){
 for(int mode=0;mode<2;mode++)for(int axis=0;axis<2;axis++)for(int bit=0;bit<4;bit++){
  HDC screen=GetDC(0),mem=CreateCompatibleDC(screen);HBITMAP image=CreateCompatibleBitmap(screen,16,16);HGDIOBJ old=SelectObject(mem,image);BYTE mask[32];ZeroMemory(mask,sizeof(mask));
  for(int y=0;y<16;y++)for(int x=0;x<16;x++){
   int set=((axis?y:x)>>bit)&1;
   SetPixelV(mem,x,y,!mode&&set?RGB(255,255,255):RGB(0,0,0));
   if(mode&&set)mask[y*2+x/8]|=128>>(x%8);
  }
  SelectObject(mem,old);HBITMAP mb=CreateBitmap(16,16,1,1,mask);ICONINFO info;ZeroMemory(&info,sizeof(info));info.fIcon=TRUE;info.hbmColor=image;info.hbmMask=mb;
  HICON icon=CreateIconIndirect(&info);if(!icon)ExitProcess(16);
  for(int sz=0;sz<2;sz++){char name[60];wsprintfA(name,"A:\\%c%c%d%d.BMP",mode?'M':'C',axis?'Y':'X',bit,sz);exporticon(icon,sz?20:16,DI_NORMAL,RGB(255,255,255),name);}
  DestroyIcon(icon);DeleteObject(image);DeleteObject(mb);DeleteDC(mem);ReleaseDC(0,screen);
 }
}

static unsigned exported_icons;
static void exporticons(void){
 HICON icons[4]={(HICON)SendMessageA(computer,WM_GETICON,0,0),(HICON)SendMessageA(computer,WM_GETICON,1,0),(HICON)GetClassLongA(computer,-34),(HICON)GetClassLongA(computer,GCL_HICON)};
 for(int k=0;k<4;k++)if(icons[k])exported_icons|=1u<<k;
 for(int n=0;n<4;n++)if(icons[n])for(int sz=0;sz<2;sz++)for(int bg=0;bg<3;bg++){
  char path[60];int size=sz?20:16;wsprintfA(path,"A:\\I%d%d%d.BMP",n,sz,bg);exporticon(icons[n],size,DI_NORMAL,bg==0?RGB(0,0,128):bg==1?RGB(255,255,255):RGB(0,0,0),path);
 }
}


static void rawbitmap(HDC dc,HBITMAP image,const char*path){
 BITMAP b;if(!GetObjectA(image,sizeof(b),&b)||b.bmWidth!=16||b.bmHeight!=16)ExitProcess(18);BITMAPINFO info;ZeroMemory(&info,sizeof(info));info.bmiHeader.biSize=40;info.bmiHeader.biWidth=16;info.bmiHeader.biHeight=16;info.bmiHeader.biPlanes=1;info.bmiHeader.biBitCount=24;info.bmiHeader.biSizeImage=768;BYTE raw[822];ZeroMemory(raw,sizeof(raw));BITMAPFILEHEADER*f=(BITMAPFILEHEADER*)raw;f->bfType=0x4d42;f->bfSize=822;f->bfOffBits=54;for(int n=0;n<40;n++)raw[14+n]=((BYTE*)&info.bmiHeader)[n];if(GetDIBits(dc,image,0,16,raw+54,&info,DIB_RGB_COLORS)!=16)ExitProcess(19);savebytes(path,raw,sizeof(raw));
}
static void exportpalette(void){
 HDC dc=GetDC(0);PALETTEENTRY p[256];if(GetSystemPaletteEntries(dc,0,256,p)!=256)ExitProcess(20);savebytes("A:\\PAL.BIN",p,sizeof(p));ReleaseDC(0,dc);
 HICON icon=(HICON)SendMessageA(computer,WM_GETICON,0,0);if(!icon)return;ICONINFO i;if(!GetIconInfo(icon,&i))ExitProcess(21);dc=GetDC(0);rawbitmap(dc,i.hbmColor,"A:\\SOURCEC.BMP");rawbitmap(dc,i.hbmMask,"A:\\SOURCEM.BMP");DeleteObject(i.hbmColor);DeleteObject(i.hbmMask);ReleaseDC(0,dc);
 const COLORREF colors[]={RGB(0,0,0),RGB(128,0,0),RGB(0,128,0),RGB(128,128,0),RGB(0,0,128),RGB(128,0,128),RGB(0,128,128),RGB(192,192,192),RGB(128,128,128),RGB(255,0,0),RGB(0,255,0),RGB(255,255,0),RGB(0,0,255),RGB(255,0,255),RGB(0,255,255),RGB(255,255,255),PALETTEINDEX(8),PALETTEINDEX(9),PALETTEINDEX(10),PALETTEINDEX(11)};
 for(int n=0;n<20;n++){char path[60];wsprintfA(path,"A:\\V%02d.BMP",n);exporticon(icon,20,DI_NORMAL,colors[n],path);}
}

static void screengrid(void){
 HWND grid=CreateWindowExA(0,"STATIC","Win95LX Icon ROP Reference",WS_POPUP|WS_VISIBLE,300,150,380,260,0,0,GetModuleHandleA(0),0);if(!grid)ExitProcess(25);SetForegroundWindow(grid);UpdateWindow(grid);HDC dc=GetDC(grid);
 HICON icon=(HICON)SendMessageA(computer,WM_GETICON,0,0);if(!icon)ExitProcess(26);
 const COLORREF colors[]={RGB(0,0,0),RGB(128,0,0),RGB(0,128,0),RGB(128,128,0),RGB(0,0,128),RGB(128,0,128),RGB(0,128,128),RGB(192,192,192),RGB(128,128,128),RGB(255,0,0),RGB(0,255,0),RGB(255,255,0),RGB(0,0,255),RGB(255,0,255),RGB(0,255,255),RGB(255,255,255),PALETTEINDEX(8),PALETTEINDEX(9),PALETTEINDEX(10),PALETTEINDEX(11)};
 for(int n=0;n<20;n++){int x=(n%5)*70,y=(n/5)*60;RECT r={x,y,x+70,y+60};HBRUSH brush=CreateSolidBrush(colors[n]);FillRect(dc,&r,brush);DeleteObject(brush);if(!DrawIconEx(dc,x+10,y+10,icon,20,20,0,0,DI_NORMAL))ExitProcess(27);}
 PALETTEENTRY pal[256];if(GetSystemPaletteEntries(dc,0,256,pal)!=256)ExitProcess(28);savebytes("A:\\PALGRID.BIN",pal,sizeof(pal));ReleaseDC(grid,dc);Sleep(500);
}

static void versions(void){
 OSVERSIONINFOA os;ZeroMemory(&os,sizeof(os));os.dwOSVersionInfoSize=sizeof(os);GetVersionExA(&os);used+=wsprintfA(buf+used,",\"os\":[%lu,%lu,%lu],\"versions\":[",os.dwMajorVersion,os.dwMinorVersion,os.dwBuildNumber&65535);
 HMODULE dll=LoadLibraryA("version.dll");typedef DWORD(WINAPI *SIZ)(LPCSTR,LPDWORD);typedef BOOL(WINAPI *INF)(LPCSTR,DWORD,DWORD,LPVOID);typedef BOOL(WINAPI *QUE)(LPCVOID,LPCSTR,LPVOID*,PUINT);
 SIZ size=dll?(SIZ)GetProcAddress(dll,"GetFileVersionInfoSizeA"):0;INF info=dll?(INF)GetProcAddress(dll,"GetFileVersionInfoA"):0;QUE query=dll?(QUE)GetProcAddress(dll,"VerQueryValueA"):0;
 const char*names[]={"GDI32.DLL","USER32.DLL","SHELL32.DLL","COMCTL32.DLL","EXPLORER.EXE"};static BYTE data[8192];
 for(int n=0;n<5;n++){char path[MAX_PATH];DWORD unused=0,bytes=0;LPVOID value=0;UINT length=0;int available=0;DWORD a=0,b=0;
  if(size&&info&&query&&SearchPathA(0,names[n],0,MAX_PATH,path,0)){bytes=size(path,&unused);if(bytes&&bytes<=sizeof(data)&&info(path,0,bytes,data)&&query(data,"\\",&value,&length)&&length>=52&&((DWORD*)value)[0]==0xfeef04bd){available=1;a=((DWORD*)value)[2];b=((DWORD*)value)[3];}}
  used+=wsprintfA(buf+used,"%s{\"name\":\"%s\",\"available\":%d,\"file_version\":[%lu,%lu,%lu,%lu]}",n?",":"",names[n],available,a>>16,a&65535,b>>16,b&65535);
 }
 if(dll)FreeLibrary(dll);used+=wsprintfA(buf+used,"]");
}

static void emit(const char*tag){char path[80];RECT r;GetWindowRect(computer,&r);used=wsprintfA(buf,"{\"window\":[%ld,%ld,%ld,%ld],\"screen\":[%d,%d],\"swapped\":%d,\"controls\":[",r.left,r.top,r.right-r.left,r.bottom-r.top,GetSystemMetrics(0),GetSystemMetrics(1),GetSystemMetrics(SM_SWAPBUTTON));serial=0;EnumChildWindows(computer,child,0);used+=wsprintfA(buf+used,"]");
NONCLIENTMETRICSA nc;ZeroMemory(&nc,sizeof(nc));nc.cbSize=sizeof(nc);if(!SystemParametersInfoA(SPI_GETNONCLIENTMETRICS,sizeof(nc),&nc,0))fail("{\"error\":\"ncm\"}");
used+=wsprintfA(buf+used,",\"ncm_hex\":\"");for(unsigned z=0;z<sizeof(nc);z++)used+=wsprintfA(buf+used,"%02x",((BYTE*)&nc)[z]);
int ids[]={SM_CXFRAME,SM_CYFRAME,SM_CYCAPTION,SM_CYMENU,SM_CXSIZE,SM_CYSIZE,SM_CXSMSIZE,SM_CYSMSIZE,SM_CYSMCAPTION,SM_CXVSCROLL,SM_CYHSCROLL,SM_CXSMICON,SM_CYSMICON};
used+=wsprintfA(buf+used,"\",\"system_metrics\":[");for(int j=0;j<13;j++)used+=wsprintfA(buf+used,"%s%d",j?",":"",GetSystemMetrics(ids[j]));
HDC dc=GetDC(0);used+=wsprintfA(buf+used,"],\"dpi\":%d,\"bpp\":%d,\"lcid\":%lu",GetDeviceCaps(dc,LOGPIXELSX),GetDeviceCaps(dc,BITSPIXEL)*GetDeviceCaps(dc,PLANES),GetUserDefaultLCID());ReleaseDC(0,dc);HICON ico=(HICON)SendMessageA(computer,WM_GETICON,0,0);ICONINFO ii;BITMAP ib;ZeroMemory(&ii,sizeof(ii));ZeroMemory(&ib,sizeof(ib));if(ico&&GetIconInfo(ico,&ii)){if(ii.hbmColor)GetObjectA(ii.hbmColor,sizeof(ib),&ib);if(ii.hbmColor)DeleteObject(ii.hbmColor);if(ii.hbmMask)DeleteObject(ii.hbmMask);}used+=wsprintfA(buf+used,",\"window_icon\":{\"width\":%ld,\"height\":%ld,\"bits\":%d}",ib.bmWidth,ib.bmHeight,ib.bmBitsPixel);
used+=wsprintfA(buf+used,",\"colors\":[");for(int color=0;color<25;color++)used+=wsprintfA(buf+used,"%s%lu",color?",":"",GetSysColor(color));used+=wsprintfA(buf+used,"]");versions();if(theme&&IsWindow(theme)){char label[256];HWND c=GetDlgItem(theme,100);SendMessageA(c,CB_GETLBTEXT,SendMessageA(c,CB_GETCURSEL,0,0),(LPARAM)label);used+=wsprintfA(buf+used,",\"selected\":\"%s\",\"checks\":[",label);for(int id=300;id<=370;id+=10)used+=wsprintfA(buf+used,"%s%ld",id==300?"":",",SendMessageA(GetDlgItem(theme,id),BM_GETCHECK,0,0));used+=wsprintfA(buf+used,"]");}used+=wsprintfA(buf+used,"}");wsprintfA(path,"A:\\%s.JSN",tag);save(path,buf);Sleep(3500);}
static void show(void){WinExec("explorer.exe /n,::{20D04FE0-3AEA-1069-A2D8-08002B30309D}",SW_SHOWNORMAL);for(int i=0;i<120;i++){EnumWindows(find,0);if(computer)break;Sleep(100);}if(!computer)fail("{\"error\":\"computer\"}");ShowWindow(computer,SW_RESTORE);MoveWindow(computer,100,65,512,461,TRUE);SetForegroundWindow(computer);SetCursorPos(798,598);Sleep(1600);}
void entry(void){show();emit("BEFORE");exporticons();exportsynthetic();exportpalette();screengrid();emit("AFTER");char done[200];wsprintfA(done,"{\"complete\":true,\"icon_mask\":%u,\"scope\":\"DrawIconEx API only; no Themes CPL or settings change\"}",exported_icons);save("A:\\DONE.JSN",done);ExitProcess(0);}
