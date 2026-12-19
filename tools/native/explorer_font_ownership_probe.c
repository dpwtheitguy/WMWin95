#define WINVER 0x0400
#define _WIN32_WINNT 0x0400
#define _WIN32_IE 0x0400
#include <windows.h>
#include <commctrl.h>
void *memset(void *p,int value,unsigned int n){volatile unsigned char *b=p;while(n--)*b++=(unsigned char)value;return p;}
static HWND computer,theme;static char buf[32000];static unsigned used;static int serial;static char requested[256],before_apply[256];
static void save(const char*path,const char*value){DWORD n;HANDLE f=CreateFileA(path,GENERIC_WRITE,0,0,CREATE_ALWAYS,0,0);if(f==INVALID_HANDLE_VALUE)ExitProcess(8);WriteFile(f,value,lstrlenA(value),&n,0);FlushFileBuffers(f);CloseHandle(f);}
static void progress(int preset,const char*stage){char text[128];wsprintfA(text,"{\"preset\":%d,\"stage\":\"%s\"}",preset,stage);save("A:\\PROGRESS.JSN",text);}
static void fail(const char*s){save("A:\\DONE.JSN",s);ExitProcess(2);}
static HWND prior[512];static int prior_count;
static BOOL CALLBACK collect(HWND w,LPARAM unused){(void)unused;char c[100];GetClassNameA(w,c,100);if(IsWindowVisible(w)&&!lstrcmpA(c,"CabinetWClass")){if(prior_count>=512)fail("{\"error\":\"too-many-windows\"}");prior[prior_count++]=w;}return TRUE;}
static BOOL CALLBACK find(HWND w,LPARAM unused){(void)unused;char c[100],t[100];GetClassNameA(w,c,100);GetWindowTextA(w,t,100);if(IsWindowVisible(w)&&!lstrcmpA(c,"CabinetWClass")&&!lstrcmpA(t,"My Computer")){computer=w;}return TRUE;}
static BOOL CALLBACK child(HWND w,LPARAM unused){
(void)unused;char c[100];RECT r;GetClassNameA(w,c,100);GetWindowRect(w,&r);
if(used>=28000)return FALSE;
used+=wsprintfA(buf+used,"%s{\"class\":\"%s\",\"id\":%d,\"visible\":%d,\"rect\":[%ld,%ld,%ld,%ld]",serial++?",":"",c,GetDlgCtrlID(w),IsWindowVisible(w),r.left,r.top,r.right-r.left,r.bottom-r.top);
HFONT f=(HFONT)SendMessageA(w,WM_GETFONT,0,0);LOGFONTA lf;ZeroMemory(&lf,sizeof(lf));
if(f&&GetObjectA(f,sizeof(lf),&lf)){
used+=wsprintfA(buf+used,",\"font_hex\":\"");for(unsigned z=0;z<sizeof(lf);z++)used+=wsprintfA(buf+used,"%02x",((BYTE*)&lf)[z]);used+=wsprintfA(buf+used,"\"");
HDC dc=GetDC(w);HGDIOBJ old=SelectObject(dc,f);TEXTMETRICA tm;SIZE extent;GetTextMetricsA(dc,&tm);GetTextExtentPoint32A(dc,"Address",7,&extent);
used+=wsprintfA(buf+used,",\"font_metrics\":[%ld,%ld,%ld,%ld,%ld,%ld],\"address_extent\":[%ld,%ld]",tm.tmHeight,tm.tmAscent,tm.tmDescent,tm.tmInternalLeading,tm.tmExternalLeading,tm.tmAveCharWidth,extent.cx,extent.cy);SelectObject(dc,old);ReleaseDC(w,dc);
}
if(!lstrcmpA(c,"ToolbarWindow32")){
DWORD size=(DWORD)SendMessageA(w,TB_GETBUTTONSIZE,0,0);used+=wsprintfA(buf+used,",\"button_size\":[%u,%u]",LOWORD(size),HIWORD(size));
}
if(!lstrcmpA(c,"ReBarWindow32")){
int count=(int)SendMessageA(w,RB_GETBANDCOUNT,0,0);int rows=(int)SendMessageA(w,RB_GETROWCOUNT,0,0);int height=(int)SendMessageA(w,RB_GETBARHEIGHT,0,0);
if(count<0||count>16||rows<0||rows>16)fail("{\"error\":\"band-count\"}");used+=wsprintfA(buf+used,",\"band_count\":%d,\"bar_height\":%d,\"row_heights\":[",count,height);
for(int i=0;i<rows;i++)used+=wsprintfA(buf+used,"%s%ld",i?",":"",SendMessageA(w,RB_GETROWHEIGHT,i,0));used+=wsprintfA(buf+used,"]");
}
used+=wsprintfA(buf+used,"}");return TRUE;}
static void versions(void){
 OSVERSIONINFOA os;ZeroMemory(&os,sizeof(os));os.dwOSVersionInfoSize=sizeof(os);GetVersionExA(&os);used+=wsprintfA(buf+used,",\"os\":[%lu,%lu,%lu],\"versions\":[",os.dwMajorVersion,os.dwMinorVersion,os.dwBuildNumber&65535);
 HMODULE dll=LoadLibraryA("version.dll");typedef DWORD(WINAPI *SIZ)(LPCSTR,LPDWORD);typedef BOOL(WINAPI *INF)(LPCSTR,DWORD,DWORD,LPVOID);typedef BOOL(WINAPI *QUE)(LPCVOID,LPCSTR,LPVOID*,PUINT);
 SIZ size=dll?(SIZ)GetProcAddress(dll,"GetFileVersionInfoSizeA"):0;INF info=dll?(INF)GetProcAddress(dll,"GetFileVersionInfoA"):0;QUE query=dll?(QUE)GetProcAddress(dll,"VerQueryValueA"):0;
 const char*names[]={"GDI32.DLL","USER32.DLL","SHELL32.DLL","COMCTL32.DLL","EXPLORER.EXE","THEMES.CPL"};static BYTE data[8192];
 for(int n=0;n<6;n++){char path[MAX_PATH];DWORD unused=0,bytes=0;LPVOID value=0;UINT length=0;int available=0;DWORD a=0,b=0;
  if(size&&info&&query&&SearchPathA(0,names[n],0,MAX_PATH,path,0)){bytes=size(path,&unused);if(bytes&&bytes<=sizeof(data)&&info(path,0,bytes,data)&&query(data,"\\",&value,&length)&&length>=52&&((DWORD*)value)[0]==0xfeef04bd){available=1;a=((DWORD*)value)[2];b=((DWORD*)value)[3];}}
  used+=wsprintfA(buf+used,"%s{\"name\":\"%s\",\"available\":%d,\"file_version\":[%lu,%lu,%lu,%lu]}",n?",":"",names[n],available,a>>16,a&65535,b>>16,b&65535);
 }
 if(dll)FreeLibrary(dll);used+=wsprintfA(buf+used,"]");
}
static void emit(const char*tag){char path[80];RECT r;GetWindowRect(computer,&r);used=wsprintfA(buf,"{\"hwnd\":%u,\"window\":[%ld,%ld,%ld,%ld],\"screen\":[%d,%d],\"swapped\":%d,\"controls\":[",(unsigned)computer,r.left,r.top,r.right-r.left,r.bottom-r.top,GetSystemMetrics(0),GetSystemMetrics(1),GetSystemMetrics(SM_SWAPBUTTON));serial=0;EnumChildWindows(computer,child,0);used+=wsprintfA(buf+used,"]");
NONCLIENTMETRICSA nc;ZeroMemory(&nc,sizeof(nc));nc.cbSize=sizeof(nc);if(!SystemParametersInfoA(SPI_GETNONCLIENTMETRICS,sizeof(nc),&nc,0))fail("{\"error\":\"ncm\"}");
used+=wsprintfA(buf+used,",\"ncm_hex\":\"");for(unsigned z=0;z<sizeof(nc);z++)used+=wsprintfA(buf+used,"%02x",((BYTE*)&nc)[z]);
int ids[]={SM_CXFRAME,SM_CYFRAME,SM_CYCAPTION,SM_CYMENU,SM_CXSIZE,SM_CYSIZE,SM_CXSMSIZE,SM_CYSMSIZE,SM_CYSMCAPTION,SM_CXVSCROLL,SM_CYHSCROLL,SM_CXSMICON,SM_CYSMICON};
used+=wsprintfA(buf+used,"\",\"system_metrics\":[");for(int j=0;j<13;j++)used+=wsprintfA(buf+used,"%s%d",j?",":"",GetSystemMetrics(ids[j]));
HDC dc=GetDC(0);used+=wsprintfA(buf+used,"],\"dpi\":%d,\"bpp\":%d,\"lcid\":%lu",GetDeviceCaps(dc,LOGPIXELSX),GetDeviceCaps(dc,BITSPIXEL)*GetDeviceCaps(dc,PLANES),GetUserDefaultLCID());ReleaseDC(0,dc);HICON ico=(HICON)SendMessageA(computer,WM_GETICON,0,0);ICONINFO ii;BITMAP ib;ZeroMemory(&ii,sizeof(ii));ZeroMemory(&ib,sizeof(ib));if(ico&&GetIconInfo(ico,&ii)){if(ii.hbmColor)GetObjectA(ii.hbmColor,sizeof(ib),&ib);if(ii.hbmColor)DeleteObject(ii.hbmColor);if(ii.hbmMask)DeleteObject(ii.hbmMask);}used+=wsprintfA(buf+used,",\"window_icon\":{\"width\":%ld,\"height\":%ld,\"bits\":%d}",ib.bmWidth,ib.bmHeight,ib.bmBitsPixel);
ICONMETRICSA im;ZeroMemory(&im,sizeof(im));im.cbSize=sizeof(im);if(!SystemParametersInfoA(SPI_GETICONMETRICS,sizeof(im),&im,0))fail("{\"error\":\"icon-metrics\"}");used+=wsprintfA(buf+used,",\"icon_metrics_hex\":\"");for(unsigned z=0;z<sizeof(im);z++)used+=wsprintfA(buf+used,"%02x",((BYTE*)&im)[z]);used+=wsprintfA(buf+used,"\"");
used+=wsprintfA(buf+used,",\"colors\":[");for(int color=0;color<25;color++)used+=wsprintfA(buf+used,"%s%lu",color?",":"",GetSysColor(color));used+=wsprintfA(buf+used,"]");versions();if(theme&&IsWindow(theme)){char label[256];HWND c=GetDlgItem(theme,100);SendMessageA(c,CB_GETLBTEXT,SendMessageA(c,CB_GETCURSEL,0,0),(LPARAM)label);used+=wsprintfA(buf+used,",\"selected\":\"%s\",\"checks\":[",label);for(int id=300;id<=370;id+=10)used+=wsprintfA(buf+used,"%s%ld",id==300?"":",",SendMessageA(GetDlgItem(theme,id),BM_GETCHECK,0,0));used+=wsprintfA(buf+used,"]");}used+=wsprintfA(buf+used,",\"requested\":\"%s\",\"before_apply_selected\":\"%s\"}",requested,before_apply);wsprintfA(path,"A:\\%s.JSN",tag);save(path,buf);Sleep(3500);}
static void show(void){prior_count=0;EnumWindows(collect,0);computer=0;UINT launch=WinExec("explorer.exe /n,::{20D04FE0-3AEA-1069-A2D8-08002B30309D}",SW_SHOWNORMAL);if(launch<=31)fail("{\"error\":\"explorer-launch\"}");for(int i=0;i<120;i++){EnumWindows(find,0);if(computer)break;Sleep(100);}if(!computer)fail("{\"error\":\"computer\"}");ShowWindow(computer,SW_RESTORE);MoveWindow(computer,100,65,512,461,TRUE);SetForegroundWindow(computer);SetCursorPos(798,598);Sleep(1600);}

static const char*names[]={"Dangerous Creatures (256 color)","Leonardo da Vinci (256 color)","The Golden Era (high color)","Mystery (high color)","Nature (high color)","Inside your Computer (high color)","Science (256 color)","The 60's USA (256 color)","Sports (256 color)","Travel (high color)","Windows 95 (256 color)","More Windows (high color)","Windows Default"};
static void close_owned(HWND w){PostMessageA(w,WM_SYSCOMMAND,SC_CLOSE,0);for(int n=0;n<120&&IsWindowVisible(w);n++){MSG msg;while(PeekMessageA(&msg,0,0,0,PM_REMOVE)){TranslateMessage(&msg);DispatchMessageA(&msg);}Sleep(50);}if(IsWindowVisible(w))fail("{\"error\":\"close-owned-window\"}");}
void entry(void){int first=0,last=13;char *args=GetCommandLineA();if(*args=='"'){args++;while(*args&&*args!='"')args++;if(*args)args++;}else while(*args&&*args!=' ')args++;while(*args==' ')args++;if(*args){first=0;while(*args>='0'&&*args<='9')first=first*10+*args++-'0';while(*args==' ')args++;last=0;while(*args>='0'&&*args<='9')last=last*10+*args++-'0';if(first<0||first>=last||last>13||*args)fail("{\"error\":\"range\"}");}progress(first,"start");show();HWND existing=computer;emit("BEFORE");WinExec("control.exe themes.cpl",SW_SHOWNORMAL);for(int i=0;i<120;i++){theme=FindWindowA(0,"Desktop Themes");if(theme)break;Sleep(100);}if(!theme)fail("{\"error\":\"themes\"}");HWND combo=GetDlgItem(theme,100);
for(int preset=first;preset<last;preset++){
 progress(preset,"select");
 LRESULT selected=SendMessageA(combo,CB_FINDSTRINGEXACT,-1,(LPARAM)names[preset]);if(selected==CB_ERR)fail("{\"error\":\"preset\"}");SendMessageA(combo,CB_SETCURSEL,selected,0);SendMessageA(combo,CB_GETLBTEXT,SendMessageA(combo,CB_GETCURSEL,0,0),(LPARAM)requested);if(lstrcmpA(requested,names[preset]))fail("{\"error\":\"selection-roundtrip\"}");SendMessageA(theme,WM_COMMAND,MAKEWPARAM(100,CBN_SELCHANGE),(LPARAM)combo);SendMessageA(theme,WM_COMMAND,MAKEWPARAM(100,CBN_SELENDOK),(LPARAM)combo);Sleep(300);
 for(int id=300;id<=370;id+=10){HWND button=GetDlgItem(theme,id);int want=id==360||id==370;if((int)SendMessageA(button,BM_GETCHECK,0,0)!=want)SendMessageA(button,BM_CLICK,0,0);if((int)SendMessageA(button,BM_GETCHECK,0,0)!=want)fail("{\"error\":\"filter\"}");}
 SendMessageA(combo,CB_GETLBTEXT,SendMessageA(combo,CB_GETCURSEL,0,0),(LPARAM)before_apply);
 HWND apply=GetDlgItem(theme,400);if(!IsWindowEnabled(apply))fail("{\"error\":\"apply-disabled\"}");progress(preset,"apply");SendMessageA(apply,BM_CLICK,0,0);Sleep(1200);computer=existing;ShowWindow(existing,SW_RESTORE);MoveWindow(existing,100,65,512,461,TRUE);SetForegroundWindow(existing);SetCursorPos(798,598);Sleep(600);char tag[12];wsprintfA(tag,"E%02d",preset);emit(tag);
 progress(preset,"cancel-themes");SendMessageA(GetDlgItem(theme,2),BM_CLICK,0,0);theme=0;Sleep(500);progress(preset,"close-explorer");close_owned(existing);progress(preset,"reopen-explorer");show();wsprintfA(tag,"N%02d",preset);emit(tag);existing=computer;if(preset+1<last){progress(preset,"reopen-themes");WinExec("control.exe themes.cpl",SW_SHOWNORMAL);for(int n=0;n<120;n++){theme=FindWindowA(0,"Desktop Themes");if(theme)break;Sleep(100);}if(!theme)fail("{\"error\":\"themes-reopen\"}");combo=GetDlgItem(theme,100);}
}
if(theme)SendMessageA(GetDlgItem(theme,2),BM_CLICK,0,0);close_owned(existing);save("A:\\DONE.JSN","{\"complete\":true,\"scope\":\"requested Fonts+Metrics range; existing before close and reopened after observed close; HWND reuse is permitted; other components off\"}");ExitProcess(0);}
