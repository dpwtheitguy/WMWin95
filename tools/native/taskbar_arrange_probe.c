#define WINVER 0x0400
#define _WIN32_WINNT 0x0400
#include <windows.h>
void entry(void){
 HWND windows[6];static char text[8192];int n=0;DWORD written;
 RECT area;SystemParametersInfoA(SPI_GETWORKAREA,0,&area,0);
 n+=wsprintfA(text+n,"{\"version\":%lu,\"work_area\":[%ld,%ld,%ld,%ld],\"cases\":[",GetVersion(),area.left,area.top,area.right-area.left,area.bottom-area.top);
 for(int i=0;i<6;i++)windows[i]=CreateWindowA("STATIC","Win95LX arrangement probe",WS_OVERLAPPEDWINDOW|WS_VISIBLE,50+i*20,50+i*20,300,250,0,0,GetModuleHandleA(0),0);
 for(int count=2;count<=6;count++)for(int mode=0;mode<3;mode++){
  if(count!=2||mode)n+=wsprintfA(text+n,",");
  if(mode==0)CascadeWindows(0,0,&area,count,windows);else TileWindows(0,mode==1?MDITILE_HORIZONTAL:MDITILE_VERTICAL,&area,count,windows);
  n+=wsprintfA(text+n,"{\"count\":%d,\"mode\":%d,\"bounds\":[",count,mode);
  for(int i=0;i<count;i++){RECT r;GetWindowRect(windows[i],&r);n+=wsprintfA(text+n,"%s[%ld,%ld,%ld,%ld]",i?",":"",r.left,r.top,r.right-r.left,r.bottom-r.top);}n+=wsprintfA(text+n,"]}");
 }
 n+=wsprintfA(text+n,"]}");
 HANDLE f=CreateFileA("a:\\arrange.jsn",GENERIC_WRITE,0,0,CREATE_ALWAYS,FILE_ATTRIBUTE_NORMAL,0);if(f!=INVALID_HANDLE_VALUE){WriteFile(f,text,n,&written,0);FlushFileBuffers(f);CloseHandle(f);}
 for(int i=0;i<6;i++){DestroyWindow(windows[i]);}
 ExitProcess(0);
}
