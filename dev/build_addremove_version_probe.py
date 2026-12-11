#!/usr/bin/env python3
"""Read original CPL/control versions into private reference media."""
import argparse,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from stage_command_button_assets import build_harness
SOURCE=r'''#include <windows.h>
#pragma GCC diagnostic ignored "-Wcast-function-type"
static char data[4096];static unsigned used;
static void s(const char*x){while(*x)data[used++]=*x++;}
static void n(DWORD x){char a[16];unsigned k=0;do{a[k++]=(char)('0'+x%10);x/=10;}while(x);while(k)data[used++]=a[--k];}
static void version(const char*name){char path[512];GetSystemDirectoryA(path,sizeof(path));lstrcatA(path,"\\");lstrcatA(path,name);HMODULE lib=LoadLibraryA("VERSION.DLL");typedef DWORD(WINAPI*S)(LPCSTR,LPDWORD);typedef BOOL(WINAPI*R)(LPCSTR,DWORD,DWORD,LPVOID);typedef BOOL(WINAPI*Q)(LPCVOID,LPCSTR,LPVOID*,PUINT);S size=(S)GetProcAddress(lib,"GetFileVersionInfoSizeA");R read=(R)GetProcAddress(lib,"GetFileVersionInfoA");Q query=(Q)GetProcAddress(lib,"VerQueryValueA");DWORD unused=0,length=size?size(path,&unused):0;s("\"");s(name);s("\":");if(length&&length<1048576&&read&&query){void*buffer=LocalAlloc(LPTR,length);DWORD*fixed=0;UINT count=0;if(buffer&&read(path,0,length,buffer)&&query(buffer,"\\",(LPVOID*)&fixed,&count)&&count>=16&&fixed[0]==0xfeef04bd){s("[");n(fixed[2]>>16);s(",");n(fixed[2]&65535);s(",");n(fixed[3]>>16);s(",");n(fixed[3]&65535);s("]");}else s("null");if(buffer)LocalFree(buffer);}else s("null");if(lib)FreeLibrary(lib);if(lstrcmpiA(name,"APPWIZ.CPL")==0)CopyFileA(path,"A:\\APPWIZ.CPL",FALSE);}
void entry(void){s("{");version("APPWIZ.CPL");s(",");version("COMCTL32.DLL");s(",");version("SHELL32.DLL");s("}\r\n");DWORD written;HANDLE f=CreateFileA("A:\\VERSIONS.JSN",GENERIC_WRITE,0,0,CREATE_ALWAYS,FILE_ATTRIBUTE_NORMAL,0);if(f!=INVALID_HANDLE_VALUE){WriteFile(f,data,used,&written,0);FlushFileBuffers(f);CloseHandle(f);}ExitProcess(0);}
'''
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();build_harness(a.output,SOURCE)
