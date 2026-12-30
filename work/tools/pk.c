// pk <pid> <keycode> [hold_ms]: key down, hold, key up, posted only to that process
#include <ApplicationServices/ApplicationServices.h>
#include <stdlib.h>
#include <unistd.h>
int main(int c,char**v){ if(c<3) return 2; pid_t p=atoi(v[1]); CGKeyCode k=atoi(v[2]); int h=c>3?atoi(v[3]):150;
 CGEventRef d=CGEventCreateKeyboardEvent(NULL,k,true), u=CGEventCreateKeyboardEvent(NULL,k,false);
 CGEventPostToPid(p,d); usleep(h*1000); CGEventPostToPid(p,u); CFRelease(d); CFRelease(u); return 0;}
