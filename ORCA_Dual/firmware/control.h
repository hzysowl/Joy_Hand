// Portable, bench-only control math. Define positions and directions by calibration.
#pragma once
#include <stdint.h>
#include <stdbool.h>
#include <math.h>
#include <stdlib.h>
typedef struct {
    int zero,qs,raw[2],cpn[2],home[2],wind[2];
} Cal;
typedef struct {float q, a, b;} Sample; // deg, N, N
enum {PERIOD=25, LIMIT_STEPS=135, FOLLOW=22};
static inline float sat(float x,float l,float h){return fminf(h,fmaxf(l,x));}
static inline int step(int target,int last,int limit){
    return last+(int)sat(target-last,-limit,limit);
}
static inline bool valid_cal(Cal c){
    if(c.zero<0 || c.zero>4095 || (c.qs!=1 && c.qs!=-1)) return false;
    for(int i=0;i<2;i++){
        if(c.wind[i]!=1 && c.wind[i]!=-1) return false;
        if(c.home[i]<400||c.home[i]>620) return false;
        if(c.raw[i]<-8000000||c.raw[i]>8000000) return false;
        if(c.cpn[i]<-1000000||c.cpn[i]>1000000||abs(c.cpn[i])<1000) return false;
    }
    return true;
}
static inline Sample decode(Cal c,int angle,int32_t A,int32_t B){
    int t=((angle-c.zero+6144)%4096)-2048;
    return (Sample){c.qs*t*(360.f/4096),(A-c.raw[0])/(float)c.cpn[0],(B-c.raw[1])/(float)c.cpn[1]};
}
static inline bool safe(Sample s){
    return fabsf(s.q)<=3.f && s.a>=.18f && s.b>=.18f && s.a<=4.3f && s.b<=4.3f && fabsf(s.a-s.b)<=1.6f;
}
static inline bool neutral(Sample s){
    return safe(s)&&fabsf(s.q)<=.55f&&fabsf(s.a-s.b)<=.32f&&s.a>=.42f&&s.b>=.42f&&s.a<=.98f&&s.b<=.98f;
}
static inline float tendon(float x){return .35f*fmaxf(0,x)+.70f*fmaxf(0,x-4.f);}
// qref degrees, add mm relative to 2 mm symmetric hand-set preload.
// Correct the mean force and angle separately; limit trims. Lock excludes both.
static inline void command(Cal c,Sample s,float qref,float add,bool trim,int out[2]){
    float mean=(s.a+s.b)*.5f;
    float cm=add+(trim?sat(.20f*(tendon(2.f+add)-mean),-.22f,.22f):0.f);
    float d=18.f*sinf(qref*.01745329252f)+(trim?sat(.12f*(qref-s.q),-.16f,.16f):0.f);
    for(int i=0;i<2;i++){
        float mm=cm+(i?-d:d);
        out[i]=c.home[i]+c.wind[i]*(int)lroundf(mm/(8.f*5.235987756f/1024.f));
    }
}
static inline bool inside(Cal c,int i,int count){return abs(count-c.home[i])<=LIMIT_STEPS;}
static inline uint8_t ck(const uint8_t *p,int n){
    uint8_t x=0;for(int i=2;i<n;i++)x+=p[i]; return (uint8_t)~x;
}
// SCSCL: address 42, position/time/speed are MSB first, sync write ID 1 and 2.
static inline int sync_packet(uint8_t *p,const int pos[2]){
    p[0]=p[1]=255;p[2]=254;p[3]=18;p[4]=0x83;p[5]=42;p[6]=6;
    for(int i=0;i<2;i++){
        int k=7+i*7;p[k]=1+i;p[k+1]=pos[i]>>8;p[k+2]=pos[i]&255;
        p[k+3]=0;p[k+4]=0;p[k+5]=0;p[k+6]=95; // speed in servo units
    }
    p[21]=ck(p,21);return 22;
}
