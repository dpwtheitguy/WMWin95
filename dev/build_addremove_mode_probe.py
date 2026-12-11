#!/usr/bin/env python3
"""Build an i386 original-VM display/geometry probe; execution is explicit."""
import argparse,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from stage_command_button_assets import build_harness
SOURCE=r'''#include <windows.h>
void*memset(void*p,int v,unsigned n){volatile unsigned char*b=p;for(unsigned i=0;i<n;i++)b[i]=(unsigned char)v;return p;}
static char data[2048];static unsigned used;
static void s(const char*x){while(*x)data[used++]=*x++;}
static void n(int x){char a[16];unsigned k=0;if(x<0){s("-");x=-x;}do{a[k++]=(char)('0'+x%10);x/=10;}while(x);while(k)data[used++]=a[--k];}
void entry(void){DEVMODEA d;int result=-1;for(unsigned i=0;i<256;i++){ZeroMemory(&d,sizeof(d));d.dmSize=sizeof(d);if(!EnumDisplaySettingsA(0,i,&d))break;if(d.dmPelsWidth==1280&&d.dmPelsHeight==1024&&d.dmBitsPerPel==8){d.dmFields=DM_PELSWIDTH|DM_PELSHEIGHT|DM_BITSPERPEL;result=ChangeDisplaySettingsA(&d,0);break;}}Sleep(1200);RECT r;HWND w=FindWindowA("#32770","Add/Remove Programs Properties");ZeroMemory(&r,sizeof(r));if(w){GetWindowRect(w,&r);SetForegroundWindow(w);RedrawWindow(w,0,0,RDW_INVALIDATE|RDW_ERASE|RDW_UPDATENOW|RDW_FRAME|RDW_ALLCHILDREN);Sleep(300);}OSVERSIONINFOA v;ZeroMemory(&v,sizeof(v));v.dwOSVersionInfoSize=sizeof(v);GetVersionExA(&v);HDC dc=GetDC(0);s("{\"change_result\":");n(result);s(",\"width\":");n(GetSystemMetrics(SM_CXSCREEN));s(",\"height\":");n(GetSystemMetrics(SM_CYSCREEN));s(",\"depth\":");n(GetDeviceCaps(dc,BITSPIXEL));s(",\"dpi\":");n(GetDeviceCaps(dc,LOGPIXELSX));s(",\"swap_buttons\":");n(GetSystemMetrics(SM_SWAPBUTTON));s(",\"build\":");n(v.dwBuildNumber&0xffff);s(",\"window\":[");n(r.left);s(",");n(r.top);s(",");n(r.right-r.left);s(",");n(r.bottom-r.top);s("]}\r\n");ReleaseDC(0,dc);DWORD written;HANDLE f=CreateFileA("A:\\MODE.JSN",GENERIC_WRITE,0,0,CREATE_ALWAYS,FILE_ATTRIBUTE_NORMAL,0);if(f!=INVALID_HANDLE_VALUE){WriteFile(f,data,used,&written,0);FlushFileBuffers(f);CloseHandle(f);}ExitProcess(0);}
'''
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--size',choices=('800','1280'),default='1280');a=p.parse_args();source=SOURCE if a.size=='1280'else SOURCE.replace('d.dmPelsWidth==1280&&d.dmPelsHeight==1024','d.dmPelsWidth==800&&d.dmPelsHeight==600');build_harness(a.output,source)
