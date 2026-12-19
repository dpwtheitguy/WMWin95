/* Owned Wine preview parent. No saver assets; protocol1, fixed native152x112. */
#define WINVER 0x0400
#include <windows.h>
static char base[MAX_PATH],stopfile[MAX_PATH],pingfile[MAX_PATH];
static DWORD last_ping,last_seen;
static LRESULT CALLBACK proc(HWND w,UINT m,WPARAM a,LPARAM b){
 if(m==WM_TIMER){
  if(GetFileAttributesA(stopfile)!=INVALID_FILE_ATTRIBUTES){DestroyWindow(w);return 0;}
  DWORD value=0,n=0;HANDLE f=CreateFileA(pingfile,GENERIC_READ,FILE_SHARE_READ|FILE_SHARE_WRITE,0,OPEN_EXISTING,0,0);
  if(f!=INVALID_HANDLE_VALUE){if(ReadFile(f,&value,4,&n,0)&&n==4&&value!=last_ping){last_ping=value;last_seen=GetTickCount();}CloseHandle(f);}
  if(GetTickCount()-last_seen>5000)DestroyWindow(w);
  return 0;
 }
 if(m==WM_DESTROY){PostQuitMessage(0);return 0;}
 return DefWindowProcA(w,m,a,b);
}
void entry(void){
 const char*p=GetCommandLineA();if(*p=='"'){p++;while(*p&&*p!='"')p++;if(*p)p++;}else while(*p&&*p!=' ')p++;while(*p==' ')p++;
 char token[33];unsigned i;for(i=0;i<32;i++){char c=p[i];if(!((c>='0'&&c<='9')||(c>='a'&&c<='f')))ExitProcess(2);token[i]=c;}token[32]=0;p+=32;while(*p==' ')p++;if(*p)ExitProcess(2);
 wsprintfA(base,"C:\\Win95LX\\Preview\\%s",token);wsprintfA(stopfile,"%s\\stop",base);wsprintfA(pingfile,"%s\\ping",base);
 HINSTANCE instance=GetModuleHandleA(0);WNDCLASSA c={0};c.lpfnWndProc=proc;c.hInstance=instance;c.lpszClassName="Win95LXOwnedPreview";c.hbrBackground=(HBRUSH)GetStockObject(BLACK_BRUSH);if(!RegisterClassA(&c))ExitProcess(3);
 char title[100];wsprintfA(title,"Win95LX Preview %s",token);
 /* NOACTIVATE+TOOLWINDOW, off-screen, with explicit non-activating show. */
 HWND w=CreateWindowExA(0x08000080,c.lpszClassName,title,WS_POPUP,-32000,-32000,152,112,0,0,instance,0);if(!w)ExitProcess(4);
 HWND child=CreateWindowExA(0,"STATIC","",WS_CHILD|WS_VISIBLE|SS_BLACKRECT,0,0,152,112,w,0,instance,0);if(!child)ExitProcess(5);
 ShowWindow(w,SW_SHOWNOACTIVATE);last_seen=GetTickCount();if(!SetTimer(w,1,250,0))ExitProcess(7);
 char ready[MAX_PATH],temp[MAX_PATH],value[180];wsprintfA(ready,"%s\\ready",base);wsprintfA(temp,"%s\\ready.tmp",base);
 int length=wsprintfA(value,"version=1\nhwnd=%u\npid=%u\nwidth=152\nheight=112\n",(unsigned)child,(unsigned)GetCurrentProcessId());DWORD written;
 HANDLE f=CreateFileA(temp,GENERIC_WRITE,0,0,CREATE_NEW,FILE_ATTRIBUTE_NORMAL,0);BOOL ok=f!=INVALID_HANDLE_VALUE&&WriteFile(f,value,length,&written,0)&&written==(DWORD)length;if(ok)ok=FlushFileBuffers(f);if(f!=INVALID_HANDLE_VALUE)CloseHandle(f);if(!ok||!MoveFileA(temp,ready))ExitProcess(6);
 MSG message;while(GetMessageA(&message,0,0,0)>0){TranslateMessage(&message);DispatchMessageA(&message);}ExitProcess(0);
}
