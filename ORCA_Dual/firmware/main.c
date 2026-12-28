// Joy Hand ORCA Dual 0.2. RP2040 Pico. Wired gate is active HIGH, fail OFF.
// Commands via USB CDC, newline terminated. See docs/CONTROL.md.
#include <stdio.h>
#include <string.h>
#include <limits.h>
#include <errno.h>
#include "pico/stdlib.h"
#include "pico/stdio_usb.h"
#include "hardware/i2c.h"
#include "hardware/uart.h"
#include "hardware/watchdog.h"
#include "hardware/sync.h"
#include "control.h"
enum {DIR=2, GATE=15, KEY=16, SDA=8, SCL=9};
static const int dataPin[2]={4,6}, clkPin[2]={5,7};
static int32_t raw[2];
static uint32_t last[2],dt[2],angle_at;
static int angle=-1,valid[2];
static Cal cal;
static bool calibrated=false,enabled=false,seen_release=false;
static uint32_t ms(void){return to_ms_since_boot(get_absolute_time());}
static bool held(void){return !gpio_get(KEY)&&stdio_usb_connected();}
static void off(void){
    gpio_put(GATE,0);
    gpio_put(DIR,1);
    enabled=false;
}
static void input(int p){gpio_init(p);gpio_set_dir(p,GPIO_IN);gpio_pull_up(p);}
static void output(int p,int v){gpio_init(p);gpio_put(p,v);gpio_set_dir(p,GPIO_OUT);}
static void init(void){
    output(GATE,0);input(KEY);output(DIR,1);
    for(int i=0;i<2;i++){input(dataPin[i]);output(clkPin[i],0);}
    i2c_init(i2c0,400000);
    gpio_set_function(SDA,GPIO_FUNC_I2C);gpio_set_function(SCL,GPIO_FUNC_I2C);
    uart_init(uart0,1000000);
    uart_set_format(uart0,8,1,UART_PARITY_NONE);
    gpio_set_function(0,GPIO_FUNC_UART);gpio_set_function(1,GPIO_FUNC_UART);gpio_pull_up(1);
    stdio_init_all();watchdog_enable(240,true);
}
static int read_angle(void){
    uint8_t reg=0x0B,p[3]; // STATUS, RAW ANGLE H/L
    if(i2c_write_timeout_us(i2c0,0x36,&reg,1,true,1400)!=1 ||
       i2c_read_timeout_us(i2c0,0x36,p,3,false,1600)!=3 ||
       (p[0]&0x38)!=0x20)return -1; // MD=1, no ML or MH
    return ((p[1]&15)<<8)|p[2];
}
static void sense(void){
    for(int i=0;i<2;i++){
        int d=dataPin[i],c=clkPin[i];
        if(gpio_get(d))continue;
        uint32_t v=0,irq=save_and_disable_interrupts();
        for(int k=0;k<25;k++){
            gpio_put(c,1);busy_wait_us_32(1);
            if(k<24)v=(v<<1)|gpio_get(d);
            gpio_put(c,0);busy_wait_us_32(1);
        }
        restore_interrupts(irq);
        // No ready transition after 25th clock means a stuck-low link.
        bool released=gpio_get(d);
        uint32_t now=ms();dt[i]=now-last[i];last[i]=now;
        raw[i]=(int32_t)(v^0x800000u)-8388608;
        if(!released||abs(raw[i])>=8200000||dt[i]<6||dt[i]>32)valid[i]=0;
        else if(valid[i]<5)valid[i]++;
    }
    if(ms()-angle_at>=4){angle=read_angle();angle_at=ms();}
}
static bool fresh(void){
    return angle>=0 && ms()-angle_at<20 && valid[0]>=4 && valid[1]>=4 &&
        ms()-last[0]<36 && ms()-last[1]<36;
}
static Sample measured(void){return decode(cal,angle,raw[0],raw[1]);}
static void stream(void){
    printf("S,%lu,%d,%ld,%ld,%lu,%lu,%d",(unsigned long)ms(),angle,(long)raw[0],(long)raw[1],
           (unsigned long)dt[0],(unsigned long)dt[1],fresh());
    if(calibrated&&fresh()){
        Sample s=measured();printf(",%d,%d,%d",(int)lroundf(s.q*1000),(int)lroundf(s.a*1000),(int)lroundf(s.b*1000));
    }
    puts("");
}
// Power-off average. Reject large angular motion, unwrap across 4095/0.
static void average(void){
    off();
    if(!fresh()){puts("AVG NOT READY");return;}
    int32_t a=0,b=0,q=0;int zero=angle;
    uint32_t prev0=last[0],prev1=last[1],start=ms();
    for(int n=0;n<40;){
        sense();watchdog_update();
        int diff=((angle-zero+6144)%4096)-2048;
        if(!fresh()||ms()-start>1500||abs(diff)>6||!stdio_usb_connected()){
            puts("AVG UNSTABLE");return;
        }
        if(last[0]!=prev0 && last[1]!=prev1){
            prev0=last[0];prev1=last[1];n++;
            a+=raw[0];b+=raw[1];q+=diff;
        }
        sleep_us(200);
    }
    printf("AVG,%d,%ld,%ld\n",(zero+(int)lroundf(q/40.f)+4096)%4096,
           (long)lroundf(a/40.f),(long)lroundf(b/40.f));
}
// Direction of external buffers: GP2 LOW enables TX, HIGH enables RX.
static bool send_frame(uint8_t *p,int n){
    if(!enabled||!held()){off();return false;}
    while(uart_is_readable(uart0))uart_getc(uart0);
    uint32_t irq=save_and_disable_interrupts();
    gpio_put(DIR,0);busy_wait_us_32(2);
    uart_write_blocking(uart0,p,n);uart_tx_wait_blocking(uart0);gpio_put(DIR,1);
    restore_interrupts(irq);
    return true;
}
static bool reply(int id,int len,uint8_t *payload){
    uint8_t p[20];int k=0;
    uint32_t t=time_us_32();
    while(k<len+6 && time_us_32()-t<1800){
        if(!uart_is_readable(uart0))continue;
        uint8_t x=uart_getc(uart0);
        if(k<2&&x!=0xff){k=0;continue;}p[k++]=x;
    }
    if(k!=len+6||p[2]!=id||p[3]!=len+2||p[4]!=0||p[k-1]!=ck(p,k-1))return false;
    if(len)memcpy(payload,p+5,len);
    return true;
}
static bool readreg(int id,int addr,int n,uint8_t *out){
    uint8_t p[]={255,255,id,4,2,addr,n,0};p[7]=ck(p,7);
    return send_frame(p,8)&&reply(id,n,out);
}
static bool feedback(int id,int *pos){
    uint8_t p[8];
    if(!readreg(id,56,8,p))return false;
    *pos=p[0]*256+p[1];
    return *pos<=1023&&p[6]>=43&&p[6]<=57&&p[7]<55;
}
static bool position_mode(int id){
    uint8_t p[4];if(!readreg(id,9,4,p))return false;
    unsigned lo=p[0]*256+p[1],hi=p[2]*256+p[3];
    return lo<260&&hi>=760&&hi<=1023;
}
static bool power(bool monitor){
    if(!seen_release)return false;
    seen_release=false;
    if(!held()||(monitor&&(!calibrated||!fresh()||!neutral(measured()))))return false;
    gpio_put(GATE,1);enabled=true;
    for(int j=0;j<360;j++){
        sense();watchdog_update();
        if(!held()||(monitor&&(!fresh()||!safe(measured())))){off();return false;}
        sleep_ms(1);
    }
    return true;
}
static bool syncpos(int a,int b){
    int pos[]={a,b};uint8_t p[22];int n=sync_packet(p,pos);
    return send_frame(p,n);
}
static bool torque_on(void){
    uint8_t p[]={255,255,254,8,0x83,40,1,1,1,2,1,0};p[11]=ck(p,11);
    return send_frame(p,12);
}
static bool bench_abort(void){
    if(!held())return true;
    int c=getchar_timeout_us(0);
    return c>=0 && c!='\n' && c!='\r';
}
// Setup is only for unloaded horns with lines removed. PROBE does not change EEPROM.
static void probe(void){
    if(!power(false)){off();puts("NO ENABLE");return;}
    for(int i=1;i<=2;i++){int p=-1;bool ok=feedback(i,&p)&&position_mode(i);
        printf("ID %d pos %d mode+telemetry %d\n",i,p,ok);}
    off();
}
static void dry(int j){
    if(abs(j)>10||!power(false)){off();puts("NO ENABLE");return;}
    int p[2];
    for(int i=0;i<2;i++)if(!feedback(i+1,&p[i])||!position_mode(i+1)||abs(p[i]-511)>100)goto fail;
    if(!syncpos(p[0],p[1])||!torque_on())goto fail;
    for(int k=0;k<155;k++){
        int dx=(k<60?0:(k<110?j:0));
        if(bench_abort())goto fail;
        if(k%5==0&&!syncpos(p[0]+dx,p[1]+dx))goto fail;
        if(k%20==0){
            int a,b;if(!feedback(1,&a)||!feedback(2,&b))goto fail;
            printf("DRY,%d,%d\n",a,b);
        }
        watchdog_update();sleep_ms(10);
    }
    off();puts("DRY END");return;
fail:off();puts("DRY ABORT");
}
static void trial(bool trim,int q100,int um){
    const char *reason="precheck";
    if(abs(q100)>200||um<0||um>4000||!power(true))goto stop;
    int prev[2],actual[2],tgt[2];int stable=0;
    for(int i=0;i<2;i++){
        reason="not home / mode / voltage";
        if(!position_mode(i+1)||!feedback(i+1,&prev[i])||abs(prev[i]-cal.home[i])>7)goto stop;
    }
    reason="enable";
    if(!neutral(measured())||!syncpos(prev[0],prev[1])||!torque_on())goto stop;
    uint32_t t0=ms(),due=t0;int k=0;
    for(;;){
        watchdog_update();sense();
        reason="key / serial stop";if(bench_abort())goto stop;
        reason="stale / magnet / ADC";if(!fresh())goto stop;
        Sample s=measured();reason="angle / force";if(!safe(s))goto stop;
        uint32_t now=ms();
        if((int32_t)(now-due)<0){sleep_us(200);continue;}
        reason="deadline";if(now-due>12)goto stop;due+=PERIOD;
        int t=(int)(now-t0);
        // 0.5s at base, 3s ramp in, 8s steady, 3s return, 0.5s settle.
        float f=sat(fminf((t-500)/3000.f,(14500-t)/3000.f),0,1);
        float q=q100*.01f*f;
        if(t>=15000){reason="normal end";goto stop;}
        command(cal,s,q,um*.001f*f,trim&&t>=500&&t<14500,tgt);
        for(int i=0;i<2;i++){
            reason="feedback / voltage / temperature";
            if(!feedback(i+1,&actual[i]))goto stop;
            reason="range / following";
            if(!inside(cal,i,tgt[i])||!inside(cal,i,actual[i])||abs(prev[i]-actual[i])>FOLLOW)goto stop;
            tgt[i]=step(tgt[i],prev[i],2);
        }
        if(trim&&fabsf(q-s.q)>1.3f)stable++;else stable=0;
        reason="tracking";if(stable>=10)goto stop;
        reason="sync";if(!syncpos(tgt[0],tgt[1]))goto stop;
        prev[0]=tgt[0];prev[1]=tgt[1];
        if(k++%2==0)printf("D,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",t,(int)lroundf(q*1000),
          (int)lroundf(s.q*1000),(int)lroundf(s.a*1000),(int)lroundf(s.b*1000),prev[0],prev[1],actual[0],actual[1]);
    }
stop:off();printf("POWER OFF: %s\n",reason);
}
// Explicit commissioning only. Cannot detect two servos with the SAME ID.
// Physically unplug A and remove the cables before this operation.
static bool write_byte(int id,int reg,int value){
    uint8_t p[]={255,255,id,4,3,reg,value,0};p[7]=ck(p,7);
    if(!send_frame(p,8))return false;
    sleep_ms(20); // allow EEPROM completion; read back instead of relying on status ACK
    return held();
}
static void set_b(void){
    int pos;
    uint8_t state;
    bool ok=power(false)&&feedback(1,&pos)&&position_mode(1)&&!readreg(2,5,1,&state)
        &&write_byte(1,48,0)&&readreg(1,48,1,&state)&&state==0
        &&write_byte(1,5,2)&&write_byte(2,48,1)&&readreg(2,48,1,&state)&&state==1
        &&readreg(2,5,1,&state)&&state==2&&feedback(2,&pos);
    off();puts(ok?"B ID2 VERIFY ON REBOOT":"B FAILED CHECK ISOLATED ID AND LOCK");
}
static bool parse(int *x,int n){
    for(int i=0;i<n;i++){
        char *p=strtok(NULL," \t"),*tail;
        if(!p)return false;
        errno=0;long v=strtol(p,&tail,10);
        if(*tail||tail==p||errno||v>10000000||v< -10000000)return false;
        x[i]=(int)v;
    }
    return strtok(NULL," \t")==NULL;
}
static void dispatch(char *line){
    int x[10];
    if(!strcmp(line,"AVG")){average();return;}
    if(!strcmp(line,"RAW")){stream();return;}
    if(!strcmp(line,"PROBE")){probe();return;}
    if(!strcmp(line,"SETB ONLY_B")){calibrated=false;set_b();return;}
    if(!strcmp(line,"OFF")){off();calibrated=false;puts("DISARMED");return;}
    char *cmd=strtok(line," \t");
    if(!cmd)return;
    if(!strcmp(cmd,"CAL")){
        calibrated=false;
        if(parse(x,10)){
            cal=(Cal){x[0],x[1],{x[2],x[4]},{x[3],x[5]},{x[6],x[8]},{x[7],x[9]}};
            calibrated=valid_cal(cal);
        }
        puts(calibrated?"CAL OK":"CAL INVALID");return;
    }
    if(!strcmp(cmd,"DRY")&&parse(x,1)){calibrated=false;dry(x[0]);return;}
    if((!strcmp(cmd,"RUN")||!strcmp(cmd,"LOCK"))&&parse(x,2)){
        trial(!strcmp(cmd,"RUN"),x[0],x[1]);return;
    }
    puts("INVALID");
}
int main(void){
    init();
    char line[144];size_t n=0;bool overflow=false;
    for(;;){
        watchdog_update();sense();
        if(!stdio_usb_connected()){off();calibrated=false;seen_release=false;n=0;overflow=false;sleep_ms(1);continue;}
        if(gpio_get(KEY))seen_release=true;
        int ch=getchar_timeout_us(200);
        if(ch<0)continue;
        if(ch=='\r'||ch=='\n'){
            line[n]=0;
            if(overflow)puts("BAD LINE");
            else if(n)dispatch(line);
            off();n=0;overflow=false;
            // Do not interpret the remainder of a stop command as a new trial.
            while(getchar_timeout_us(0)>=0){}
        }else if((ch>=32&&ch<127)||ch=='\t'){
            if(n<sizeof(line)-1)line[n++]=(char)ch;else overflow=true;
        }else overflow=true;
    }
}
