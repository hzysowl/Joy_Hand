#include <assert.h>
#include <stdio.h>
#include "../firmware/control.h"
#define CLOSE(a,b) assert(fabsf((float)(a)-(float)(b))<0.0001f)
int main(void){
    Cal c={4094,1,{210,-520},{200000,-180000},{510,512},{1,-1}};
    assert(valid_cal(c));
    Sample s=decode(c,1,140210,-126520);
    CLOSE(s.q,3*360.f/4096); CLOSE(s.a,.7f); CLOSE(s.b,.7f);assert(neutral(s));
    c.zero=1;c.qs=-1;s=decode(c,4094,140210,-126520);CLOSE(s.q,3*360.f/4096);
    assert(!safe((Sample){3.1,.7,.7})&&!safe((Sample){0,.17,.7}));
    assert(!safe((Sample){0,4.31,4.31})&&!safe((Sample){0,3,.8}));
    assert(!neutral((Sample){0,1.1,1.1}));
    Cal bad=c;bad.wind[0]=0;assert(!valid_cal(bad));
    bad=c;bad.cpn[1]=0;assert(!valid_cal(bad));
    assert(!inside(c,0,646)&&inside(c,0,645));
    CLOSE(tendon(2),.7);CLOSE(tendon(6),3.5);
    assert(step(22,0,2)==2&&step(-22,0,2)==-2);
    int out[2];command(c,s,0,4,false,out);
    assert(out[0]==608&&out[1]==414);
    command(c,s,2,0,false,out);assert(out[0]>510&&out[1]>512);
    command(c,s,-2,0,false,out);assert(out[0]<510&&out[1]<512);
    uint8_t bytes[22];assert(sync_packet(bytes,(int[]){512,509})==22);
    assert(bytes[3]==18&&bytes[7]==1&&bytes[8]==2&&bytes[9]==0);
    assert(bytes[14]==2&&bytes[15]==1&&bytes[16]==253&&bytes[20]==95);
    int sum=0;for(int i=2;i<22;i++)sum+=bytes[i];assert((sum&255)==255);
    int n=0;
    for(int q=-200;q<=200;q+=5)for(int du=0;du<=4000;du+=50){
        for(int t=0;t<=1;t++){
            float angle=q*.01f, add=du*.001f;
            Sample m={angle,tendon(2+add),tendon(2+add)};
            assert(safe(m));command(c,m,angle,add,t,out);
            for(int i=0;i<2;i++)assert(inside(c,i,out[i]));
            float a=(out[0]-510)*.040906154f,b=(512-out[1])*.040906154f;
            assert(fabsf((a+b)*.5f-add)<.021f);
            assert(fabsf(asinf((a-b)/36.f)*57.29578f-angle)<.07f);
            n++;
        }
    }
    printf("PASS %d ideal operating points; wrapping, signs, packet, limits\n",n);
}
