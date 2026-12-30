#!/usr/bin/env python3
"""Host-only tests of the actual YAML 10-ms scheduler lambda.
Requires Python 3 and a C++17 compiler (g++). No hardware, ESPHome or credentials.
Usage: python3 test_r22_guard.py candidate.yaml original.yaml
"""
import pathlib
import subprocess
import sys
import tempfile
import textwrap

MOCK = r'''
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#define id(x) x
#define ESP_LOGI(...) ((void)0)
#define ESP_LOGD(...) ((void)0)
#define ESP_LOGW(...) ((void)0)
static uint32_t clock_ms=0;
uint32_t millis(){return clock_ms;}
uint32_t micros(){return clock_ms*1000U;}
using std::size_t;
namespace i2c { enum ErrorCode {ERROR_OK, ERROR_TIMEOUT, ERROR_NOT_ACKNOWLEDGED}; }
namespace media_player { enum State {MEDIA_PLAYER_STATE_IDLE, MEDIA_PLAYER_STATE_PLAYING, MEDIA_PLAYER_STATE_ANNOUNCING}; }
struct Value {float state;};
struct Script { bool active=false; bool is_running(){return active;} };
struct VA { bool is_running_or_continuous(){return false;} };
struct Text { void publish_state(const char*){} };
struct Player {media_player::State state=media_player::MEDIA_PLAYER_STATE_IDLE;};
bool led_ready=true, kimia_i2c_diag_requested=false, listen_batch_active=false,
     stop_in_progress=false, kimia_music_playing=false, kimia_mic_muted=false,
     kimia_ha_online=true;
int voice_phase=2;
Value kimia_ambient_gaze{1}, enable_voice_leds{1},
      led_brightness{35}, kimia_face_front_angle{0}, kimia_face_mirror{0};
uint32_t kimia_gaze_last_voice_ms=0, kimia_face_error_until=0,
         kimia_vad_run_since=0, kimia_vad_last_sample=0;
uint32_t kimia_xvf_led_attempt_end_ms=0;
bool kimia_xvf_led_recent=false;
float kimia_gaze_target=0;
Script listen_dsp_param,start_listening_with_sound;
VA va;
Text kimia_i2c_diag_status;
Player kimia_media_player,sendspin_group_media_player;

struct Event { char code; uint32_t start,end; bool ok; };
std::vector<Event> events;
struct Bus {
  bool fail_first_led=false, first_led=true, busy=true;
  uint8_t last_res=0,last_cmd=0, first_status=0;
  size_t reply_count=0;
  i2c::ErrorCode write_readv(uint8_t addr,const uint8_t *tx,size_t tn,uint8_t *rx,size_t rn) {
    assert(addr==0x2c);
    if(tn==51){
      assert(tx[0]==20 && tx[1]==19);
      bool fail=first_led&&fail_first_led;
      first_led=false;
      uint32_t start=clock_ms; clock_ms+=fail?32:1;
      events.push_back({'L',start,clock_ms,!fail});
      return fail?i2c::ERROR_TIMEOUT:i2c::ERROR_OK;
    }
    if(tn==3){
      last_res=tx[0]; last_cmd=tx[1];
      char c=last_res==20?'D':last_res==33&&last_cmd==0xcb?'A':'V';
      uint32_t start=clock_ms; clock_ms+=1;
      events.push_back({c,start,clock_ms,true});
      return i2c::ERROR_OK;
    }
    assert(tn==0&&rx&&rn);
    memset(rx,0,rn);
    rx[0]=(reply_count++==0 && first_status)?first_status:(busy?64:0);
    // Deliberately plausible data even when WAIT/RETRY, which must be ignored.
    if(last_res==20 && rn==5){rx[1]=90;rx[3]=1;}
    if(last_res==33 && last_cmd==0xcb && rn==17){float a=1.5f;memcpy(rx+13,&a,4);}
    clock_ms+=1;
    return i2c::ERROR_OK;
  }
} internal_i2c;
'''
MAIN = r'''
void tick(uint32_t t){ assert(t>=clock_ms); clock_ms=t; scheduler(); }
size_t reads(){size_t n=0; for(auto e:events) if(e.code!='L') ++n;return n;}
int main(int argc,char **argv){
  assert(argc==3);
  std::string mode=argv[1]; uint32_t guard=atoi(argv[2]);
  if(mode=="stream"){
    // Rapid BUSY retries during rotating LED effect, actual source lambda.
    for(uint32_t t=1000;t<=1700;t+=10) tick(t);
    assert(reads()>5);
    bool had_led=false, near=false;
    uint32_t end_led=0;
    for(auto e:events){
      if(e.code=='L'){had_led=true;end_led=e.end;}
      else if(had_led){
        uint32_t delta=e.start-end_led;
        if(delta<20) near=true;
        if(guard>0) assert(delta>=guard);
      }
    }
    if(guard==0) assert(near); // Fixture really exercises the timing conflict.
  }else if(mode=="failed-led" || mode=="failed-led-aec" || mode=="muted"){
    // LED timeout ends at 1032. Normal tick due at 1050, 18 ms after.
    internal_i2c.fail_first_led=true; voice_phase=mode=="failed-led-aec"?1:2;
    tick(1000); assert(events.size()==1 && !events[0].ok);
    tick(1040); assert(reads()==0);
    tick(1050);
    if(guard<=10){assert(reads()==1);}
    else {
      assert(reads()==0); // No read and no attempt consumed during guard.
      if(mode=="muted") kimia_mic_muted=true;
      tick(1060);
      if(mode=="muted" || guard==30) assert(reads()==0);
      else assert(reads()==1); // Deferred normal read resumes off normal tick.
      if(guard==30){tick(1070);if(mode=="muted")assert(reads()==0);else assert(reads()==1);}
    }
  }else if(mode=="diag"){
    voice_phase=0; internal_i2c.busy=false;
    tick(1000); assert(events.size()==1&&events[0].code=='L');
    kimia_i2c_diag_requested=true;
    tick(1010);
    if(guard==0) assert(reads()==1);
    else {
      assert(reads()==0);
      tick(1020); // LED finished at 1001.
      if(guard==10){assert(reads()==1);}
      else {assert(reads()==0);tick(1030);
        if(guard==30){assert(reads()==0);tick(1040);}}
      assert(reads()==1);
    }
  }else if(mode=="wait01-doa" || mode=="wait01-aec" || mode=="retry64" || mode=="unknown"){
    voice_phase=mode=="wait01-aec"?1:2;
    enable_voice_leds.state=0; internal_i2c.busy=false;
    internal_i2c.first_status=mode=="retry64"?64:mode=="unknown"?0x55:1;
    tick(1000);tick(1050);
    assert(reads()==1 && kimia_gaze_target==0);
    tick(1060);
    assert(reads()==1 && kimia_gaze_target==0);
    if(mode=="retry64"){tick(1070);assert(reads()==2 && fabs(kimia_gaze_target)>0.1);}
    else {
      for(uint32_t t=1070;t<=1150;t+=10) tick(t);
      assert(reads()==1&&kimia_gaze_target==0);
      tick(1160);
      if(mode=="unknown") assert(reads()==1 && kimia_gaze_target==0);
      else assert(reads()==2 && fabs(kimia_gaze_target)>0.1);
    }
  }else if(mode=="wait01-diag"){
    voice_phase=0;internal_i2c.busy=false;internal_i2c.first_status=1;
    tick(1000);kimia_i2c_diag_requested=true;
    tick(1030);assert(reads()==1);
    for(uint32_t t=1040;t<=1130;t+=10) tick(t);
    assert(reads()==1);
    tick(1140);assert(reads()==2);
  }else if(mode=="expert"){
    voice_phase=2;
    tick(1000);clock_ms=1010;
    assert(expert_delay()==11);
    listen_dsp_param.active=true;
    tick(1020);assert(reads()==0);
    tick(1050);assert(events.size()==1 && expert_delay()==0);
    listen_dsp_param.active=false;tick(1060);assert(reads()==1);
    kimia_xvf_led_attempt_end_ms=0xFFFFFFFAU;kimia_xvf_led_recent=true;clock_ms=4;
    assert(expert_delay()==10);
  }else return 2;
  for(auto e:events) printf("%c %u %u %u\n", e.code,e.start,e.end,e.ok);
}
'''
def scheduler(path):
    s=pathlib.Path(path).read_text()
    part=s.split("  # Horloge 10 ms pour RETRY",1)[1].split("  # Le modele STOP",1)[0]
    return textwrap.dedent(part.split("      - lambda: |-\n",1)[1])
def compile_one(path, target, guard=None):
    cpp=target.with_suffix('.cpp')
    source=scheduler(path)
    config=pathlib.Path(path).read_text()
    if "constexpr uint32_t guard_ms = 20U;" in source:
        if guard is not None:
            source=source.replace("constexpr uint32_t guard_ms = 20U;", f"constexpr uint32_t guard_ms = {guard}U;",1)
        expert=config.split("  - id: listen_dsp_param\n",1)[1].split("      - delay: !lambda |-\n",1)[1].split("      - lambda: |-\n",1)[0]
    else:
        expert="return 0;"
    cpp.write_text(MOCK+"\nuint32_t expert_delay(){\n"+textwrap.dedent(expert)+"\n}\nvoid scheduler(){\n"+source+"\n}\n"+MAIN)
    subprocess.run(["g++","-std=c++17","-O0",str(cpp),"-o",str(target)],check=True)
def run(exe,mode,guard):
    return subprocess.check_output([str(exe),mode,str(guard)],text=True)
def main():
    if len(sys.argv)!=3: raise SystemExit(__doc__)
    with tempfile.TemporaryDirectory() as d:
        old=pathlib.Path(d)/"old"; new=pathlib.Path(d)/"new"; zero=pathlib.Path(d)/"zero"
        compile_one(sys.argv[2],old); compile_one(sys.argv[1],new); compile_one(sys.argv[1],zero,0)
        for mode in ("stream","failed-led","failed-led-aec","muted","diag"):
            assert run(old,mode,0)==run(zero,mode,0), f"guard 0 changed bus sequence: {mode}"
            print("PASS equivalent guard temporarily disabled in host test:",mode)
            run(new,mode,20)
            print("PASS fixed guard 20:",mode)
        for mode in ("wait01-doa","wait01-aec","retry64","unknown","wait01-diag","expert"):
            run(new,mode,20)
            print("PASS",mode)
    print("16 scenarios passed; simulated actual R22 scheduler and Expert delay, not hardware validation.")
if __name__=="__main__":main()
