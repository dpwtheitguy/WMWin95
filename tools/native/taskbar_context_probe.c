/* Measure original taskbar popup placement using scalar Win32 input APIs.
 * Does not alter registry/settings. Writes only our private measurement files. */
#define WINVER 0x0400
#define _WIN32_WINNT 0x0400
#include <windows.h>
static HWND popup;
static BOOL CALLBACK find_popup(HWND window,LPARAM ignored){
    char name[64];(void)ignored;GetClassNameA(window,name,sizeof(name));
    if(IsWindowVisible(window)&&lstrcmpA(name,"#32768")==0)popup=window;
    return TRUE;
}
void entry(void){
    char *command=GetCommandLineA();unsigned n=0;while(command[n])n++;
    int index=n&&command[n-1]>='0'&&command[n-1]<='4'?command[n-1]-'0':0;
    HWND tray=FindWindowA("Shell_TrayWnd",0);RECT band={0,0,0,0},menu={0,0,0,0};
    GetWindowRect(tray,&band);int x=index==2?band.right-5:index==4?20:400;
    int y=index==1?band.top+1:index==3?band.bottom-2:(band.top+band.bottom)/2;
    SetForegroundWindow(tray);SetCursorPos(x,y);Sleep(200);
    POINT actual;GetCursorPos(&actual);x=actual.x;y=actual.y;
    int swapped=GetSystemMetrics(SM_SWAPBUTTON);
    mouse_event(swapped?MOUSEEVENTF_LEFTDOWN:MOUSEEVENTF_RIGHTDOWN,0,0,0,0);
    Sleep(100);mouse_event(swapped?MOUSEEVENTF_LEFTUP:MOUSEEVENTF_RIGHTUP,0,0,0,0);
    Sleep(300);EnumWindows(find_popup,0);if(popup)GetWindowRect(popup,&menu);
    RECT properties={0,0,0,0};GetWindowRect(FindWindowA(0,"Taskbar Properties"),&properties);
    char data[512],path[32];DWORD written;
    int size=wsprintfA(data,"{\"index\":%d,\"version_code\":%lu,\"swapped\":%d,\"point\":[%d,%d],\"tray\":[%ld,%ld,%ld,%ld],\"popup_visible\":%d,\"popup\":[%ld,%ld,%ld,%ld],\"properties\":[%ld,%ld,%ld,%ld]}\r\n",index,GetVersion(),swapped,x,y,band.left,band.top,band.right-band.left,band.bottom-band.top,popup!=0,menu.left,menu.top,menu.right-menu.left,menu.bottom-menu.top,properties.left,properties.top,properties.right-properties.left,properties.bottom-properties.top);
    wsprintfA(path,"a:\\ctx%d.jsn",index);
    HANDLE file=CreateFileA(path,GENERIC_WRITE,0,0,CREATE_ALWAYS,FILE_ATTRIBUTE_NORMAL,0);
    if(file!=INVALID_HANDLE_VALUE){WriteFile(file,data,size,&written,0);FlushFileBuffers(file);CloseHandle(file);}
    wsprintfA(path,"a:\\done%d.ok",index);file=CreateFileA(path,GENERIC_WRITE,0,0,CREATE_ALWAYS,FILE_ATTRIBUTE_NORMAL,0);
    if(file!=INVALID_HANDLE_VALUE){WriteFile(file,"done",4,&written,0);FlushFileBuffers(file);CloseHandle(file);}
    ExitProcess(popup?0:2);
}
