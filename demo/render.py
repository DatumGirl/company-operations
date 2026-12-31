from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from story import SCENES
import subprocess, wave, math, json, textwrap
from concurrent.futures import ThreadPoolExecutor
import shutil
ROOT=Path(__file__).resolve().parent
W,H=1280,720
DARK=(11,20,36)
PANEL=(19,32,53)
LINE=(46,66,88)
TEXT=(238,245,252)
MUTED=(161,180,200)
GREEN=(86,224,172)
CYAN=(79,203,239)
AMBER=(255,193,104)
fontroot=Path('/usr/share/fonts/truetype/dejavu')
def font(size,bold=False,mono=False):
    filename='DejaVuSansMono'+('-Bold' if bold else '')+'.ttf' if mono else 'DejaVuSans'+('-Bold' if bold else '')+'.ttf'
    return ImageFont.truetype(str(fontroot/filename),size)
def fit(draw,txt,size,max_width,bold=False,mono=False,min_size=14):
    while size>min_size and draw.textlength(txt,font=font(size,bold,mono))>max_width: size-=1
    return font(size,bold,mono)
def rr(draw,b,fill,outline=None,r=18,width=1):
    draw.rounded_rectangle(b,r,fill=fill,outline=outline,width=width)
def render(i,scene,stage):
    title,tag,lines,narration,caption=scene
    im=Image.new('RGB',(W,H),DARK);d=ImageDraw.Draw(im)
    # Background texture, restrained geometric pattern
    for x in range(0,W,64):
        d.line((x,0,x,H),fill=(15,26,43),width=1)
    for y in range(0,H,64):
        d.line((0,y,W,y),fill=(15,26,43),width=1)
    d.rectangle((0,0,W,5),fill=CYAN)
    d.text((44,27),"COMPANY OS",font=font(22,True),fill=CYAN)
    d.text((W-44-d.textlength("ACTUAL RUN • OFFLINE SIMULATION",font=font(15,True)),32),"ACTUAL RUN • OFFLINE SIMULATION",font=font(15,True),fill=MUTED)
    d.text((44,65),tag,font=font(17,True),fill=GREEN)
    d.text((44,91),title,font=fit(d,title,42,W-88,True),fill=TEXT)
    # Two region layout
    rr(d,(44,165,265,609),PANEL,LINE)
    d.text((66,184),'DEMO PROGRESS',font=font(15,True),fill=MUTED)
    d.text((64,223),f'{i+1:02}',font=font(72,True),fill=CYAN)
    d.text((162,279),'/ 20',font=font(20),fill=MUTED)
    d.line((67,327,242,327),fill=LINE,width=2)
    milestones=[('Architecture',1,7),('Day 1 workflow',8,15),('Human review',16,16),('Day 2 learning',17,17),('Extend & recap',18,20)]
    for n,(label,start,end) in enumerate(milestones):
        y=349+n*46
        active=start<=i+1<=end
        done=i+1>end
        color=GREEN if done else CYAN if active else MUTED
        d.ellipse((68,y+6,80,y+18),fill=color if (active or done) else None,outline=color,width=2)
        d.text((91,y),label,font=fit(d,label,14,153,active),fill=color)
    rr(d,(283,165,1236,609),PANEL,LINE)
    d.rectangle((284,166,1235,209),fill=(23,40,63))
    d.ellipse((307,180,319,192),fill=GREEN)
    d.text((332,176),"RUN EVIDENCE / ARCHITECTURE",font=font(17,True),fill=MUTED)
    visible=len(lines) if stage==2 else max(2,math.ceil(len(lines)/2))
    top=226
    rowheight=min(57, (357)//len(lines))
    for j,line in enumerate(lines):
        y=top+j*rowheight
        if j>=visible:
            d.line((313,y+rowheight-8,1205,y+rowheight-8),fill=(28,44,62),width=1)
            continue
        is_command=line.startswith('$') or line.startswith('Agent.run') or line.startswith('Company.agents')
        color=CYAN if is_command or line.startswith(('DISCOVER','ACTIVATE','REFERENCE','LEVEL')) else GREEN if line.startswith(('→','Observed','9 of','18 tasks','Day 2')) else TEXT
        f=fit(d,line,22 if len(lines)<7 else 20,876,False,is_command)
        d.text((309,y+4),line,font=f,fill=color)
        if j<len(lines)-1: d.line((309,y+rowheight-4,1205,y+rowheight-4),fill=(30,48,68),width=1)
    rr(d,(44,625,1236,675),(13,42,54),(35,90,109),r=13)
    d.text((62,640),caption,font=fit(d,caption,22,1160,True),fill=GREEN)
    d.rectangle((44,695,1236,700),fill=LINE)
    d.rectangle((44,695,44+int((1192*((i+.5*stage)/len(SCENES)))),700),fill=CYAN)
    im.save(ROOT/f'frame-{i:02d}-{stage}.png')
def run(cmd): subprocess.run(cmd,check=True)
def duration(path):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)]))
def voice(i):
    text=ROOT/f'voice-{i:02d}.txt'
    text.write_text(SCENES[i][3],encoding='utf-8')
    out=ROOT/f'raw-{i:02d}.wav'
    run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','lavfi','-i',f'flite=textfile={text}:voice=slt','-ar','22050','-ac','1',str(out)])
    return duration(out)
def main():
    with ThreadPoolExecutor(max_workers=4) as ex: raw=list(ex.map(voice,range(len(SCENES))))
    factor=sum(raw)/(598.0-len(SCENES)*0.6)
    print('narration raw',sum(raw),'speed factor',factor,flush=True)
    if not .5<=factor<=2: raise ValueError('unexpected narration tempo')
    durations=[]
    with wave.open(str(ROOT/'narration.wav'),'wb') as full:
        full.setnchannels(1);full.setsampwidth(2);full.setframerate(22050)
        for i,scene in enumerate(SCENES):
            render(i,scene,1);render(i,scene,2)
            output=ROOT/f'voice-{i:02d}.wav'
            run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(ROOT/f'raw-{i:02d}.wav'),'-af',f'atempo={factor:.6f},apad=pad_dur=0.6','-ar','22050','-ac','1',str(output)])
            with wave.open(str(output),'rb') as v:
                f=v.readframes(v.getnframes()); full.writeframes(f); durations.append(len(f)/2/22050)
        current=sum(durations)
        extra=max(0,600-current)
        full.writeframes(b'\x00\x00'*round(extra*22050))
        durations[-1]+=extra
    # Make visual replay frames appear progressively while the narration describes the work.
    concat=['ffconcat version 1.0']
    chapters=[]
    cursor=0
    for i,(span,scene) in enumerate(zip(durations,SCENES)):
        first=span*.48
        concat.extend([f"file 'frame-{i:02d}-1.png'",f'duration {first:.5f}',f"file 'frame-{i:02d}-2.png'",f'duration {span-first:.5f}'])
        chapters.append({'scene':i+1,'title':scene[0],'start_seconds':round(cursor,2),'end_seconds':round(cursor+span,2)})
        cursor+=span
    concat.append(f"file 'frame-{len(SCENES)-1:02d}-2.png'")
    (ROOT/'frames.ffconcat').write_text('\n'.join(concat)+'\n')
    (ROOT/'chapters.json').write_text(json.dumps(chapters,indent=2)+'\n')
    md=['# Company OS: 10-minute demo transcript','', 'A narrated replay of the real offline CLI run. All business data is synthetic.','']
    for scene,ch in zip(SCENES,chapters):
        starts=int(ch['start_seconds']);md.extend([f"## {starts//60:02d}:{starts%60:02d} — {scene[0]}",'',scene[3],''])
    (ROOT/'transcript.md').write_text('\n'.join(md))
    # Efficient H.264 video: slides change at narrative beats, audio is the main timing track.
    run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(ROOT/'frames.ffconcat'),'-i',str(ROOT/'narration.wav'),'-vf','fps=2,format=yuv420p','-c:v','libx264','-preset','fast','-crf','24','-threads','4','-c:a','aac','-b:a','48k','-ar','22050','-movflags','+faststart','-t','600',str(ROOT/'Company_OS_10_minute_demo.mp4')])
    print('video seconds',duration(ROOT/'Company_OS_10_minute_demo.mp4'),'audio seconds',duration(ROOT/'narration.wav'),flush=True)
if __name__=='__main__': main()
