// Simulate digital peripherals and servo replies, not physics or communication timing.
// The test runner supplies empty SDK headers via a temporary include path.
#include <stdint.h>
#include <stdbool.h>
#include <assert.h>
#include <stdio.h>
#include <string.h>
static int us, motor[2],idx[2],next_at[2],runs,rx,remaining,cut_us;
static uint8_t buf[32];
static bool gate,key,usb;
enum Fault {NORMAL, MAGNET, STUCK, RELEASE, DISCONNECT, TOO_HIGH, CRC, STALL};
static enum Fault fault;
static bool broken(enum Fault f){return fault==f&&us>=1300000;}
#define to_ms_since_boot(t) ((t)/1000)
#define get_absolute_time() us
#define time_us_32() (us+=2)
#define sleep_us(t) (us+=(t))
#define busy_wait_us_32(t) sleep_us(t)
#define sleep_ms(t) sleep_us((t)*1000)
#define gpio_init(p) ((void)(p))
#define gpio_set_dir(...) ((void)0)
#define gpio_pull_up(...) ((void)0)
#define gpio_set_function(...) ((void)0)
#define i2c_init(...) ((void)0)
#define uart_init(...) ((void)0)
#define uart_set_format(...) ((void)0)
#define stdio_init_all() ((void)0)
#define watchdog_enable(...) ((void)0)
#define watchdog_update() ((void)0)
#define save_and_disable_interrupts() 0
#define restore_interrupts(i) ((void)(i))
#define stdio_usb_connected() (usb&&!broken(DISCONNECT))
#define i2c_write_timeout_us(...) 1
#define i2c_read_timeout_us(i,a,p,n,e,t) ((void)(i),mock_angle(p))
#define i2c0 0
#define uart0 0
#define uart_is_readable(u) (remaining>0)
#define uart_getc(u) (remaining--,buf[rx++])
#define uart_write_blocking(u,p,n) mock_uart(p,n)
#define uart_tx_wait_blocking(u) ((void)0)
#define getchar_timeout_us(...) (-1)
static int mock_angle(uint8_t *p){p[0]=broken(MAGNET)?0:32;p[1]=8;p[2]=0;return 3;}
static void gpio_put(int p,int v){
    if(p==15){if(gate&&!v)cut_us=us;gate=v;return;}
    if((p==5||p==7)&&v){
        int i=p==7;
        if(++idx[i]==25){idx[i]=0;next_at[i]=us+12500;}
    }
}
static bool gpio_get(int p){
    if(p==16)return !key||broken(RELEASE);
    int i=p==6;
    if(i&&broken(STUCK))return true;
    if(!idx[i])return us<next_at[i];
    int val=broken(TOO_HIGH)?450000:70000;
    return (val>>(24-idx[i]))&1;
}
static void mock_uart(uint8_t *p,int n){
    assert(gate&&n==4+p[3]);
    uint8_t sum=0;for(int i=2;i<n;i++)sum+=p[i];assert(sum==255);
    if(p[4]==0x83){
        if(p[5]==42){
            runs++;
            if(!broken(STALL))for(int i=0;i<2;i++)motor[i]=256*p[8+7*i]+p[9+7*i];
        }
        return;
    }
    assert(p[4]==2&&p[2]>=1&&p[2]<=2);
    int m=motor[p[2]-1];
    rx=0;remaining=p[6]+6;
    memset(buf,0,sizeof buf);buf[0]=buf[1]=255;buf[2]=p[2];buf[3]=p[6]+2;
    if(p[5]==9){buf[7]=3;buf[8]=255;}
    else{assert(p[5]==56);buf[5]=m>>8;buf[6]=m&255;buf[11]=50;buf[12]=25;}
    sum=0;for(int i=2;i<remaining-1;i++)sum+=buf[i];
    buf[remaining-1]=(uint8_t)~sum ^ broken(CRC);
}
#define main device_main
#include "../firmware/main.c"
#undef main
static void issue(const char *s){char x[128];strcpy(x,s);dispatch(x);}
static void start(int f){
    fault=f;us=0;cut_us=0;runs=0;
    memset(idx,0,sizeof idx);memset(next_at,0,sizeof next_at);
    motor[0]=motor[1]=510;key=usb=seen_release=true;
    for(int i=0;i<150;i++){sense();sleep_ms(1);}
    assert(fresh());
}
int main(void){setvbuf(stdout,NULL,_IONBF,0);
    start(NORMAL);issue("RUN 0 0");assert(!gate&&!runs);
    issue("CAL 2 100 bad");assert(!calibrated);
    issue("CAL 2048 1 0 100000 0 100000 510 1 510 -1");assert(calibrated);
    issue("RUN 0 4001");issue("LOCK -201 50");issue("RUN 0 0 extra");assert(!runs&&!gate);
    seen_release=true;issue("AVG");issue("LOCK 0 4000");
    assert(!gate&&runs==601&&motor[0]==510&&motor[1]==510);
    issue("LOCK 0 0");assert(runs==601); // No key release since previous trial
    start(NORMAL);issue("RUN 0 100");assert(!gate&&runs==601);
    for(int f=MAGNET;f<=STALL;f++){
        start(f);issue("LOCK 0 4000");
        assert(!gate&&runs>5&&runs<150&&cut_us>=1300000);
        if(f!=STALL)assert(cut_us<1350000);
    }
    issue("OFF");assert(!calibrated);
    puts("PASS mock bench: full RUN and LOCK, invalid commands and seven injected faults");
}
