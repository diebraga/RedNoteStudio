"""Local Bubblegum to RedNote editor for macOS. Originals are read only."""
import argparse, contextlib, fcntl, json, os, re, sqlite3, subprocess as sp, tempfile, time
from pathlib import Path
from posting_history import ensure_histories
from naming import next_export
from difflib import SequenceMatcher
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd

HOME = Path.home()
SOURCE = HOME/'Downloads/Bubblegum Videos'
OUTPUT = Path(__file__).resolve().parent/'Videos'
CACHE = HOME/'Library/Application Support/RedNoteStudio'
MODEL = HOME/'.cache/openwhispr/whisper-models/ggml-base.bin'
FF = ['ffmpeg','-nostdin','-loglevel','error','-y']
PARTS = ['screen.webm','camera.webm','matte.webm','microphone.webm','metadata.json']

def run(*args, **kw):
    return sp.check_output(list(map(str,args)), **kw)

def sources(path):
    if path.is_file():
        return [path]
    return [path/n for n in PARTS]

def signature(path):
    files = sources(path)
    if not all(p.is_file() and p.stat().st_size for p in files):
        return None
    return json.dumps([(str(p),p.stat().st_size,p.stat().st_mtime_ns) for p in files])

def audio(source, dest):
    run(*FF,'-i',source,'-vn','-ar',16000,'-ac',1,dest)
    raw = run(*FF,'-i',dest,'-f','s16le','-')
    samples = np.frombuffer(raw,'<i2').astype(float)
    frames = samples[:len(samples)//800*800].reshape(-1,800)
    return np.sqrt(np.mean(frames**2,axis=1))

def transcript(wav, work):
    run('whisper-cli','-ng','-m',MODEL,'-l','zh','-f',wav,'-ml',24,'-oj','-of',work/'speech',
        stderr=sp.DEVNULL)
    rows = json.loads((work/'speech.json').read_text())['transcription']
    return [(r['offsets']['from']/1000,r['offsets']['to']/1000,
             ''.join(re.findall('[一-鿿]',r['text']))) for r in rows if '字幕' not in r['text']]

def similar(a,b):
    return SequenceMatcher(None,a,b).ratio() >= .68

def plan(voice, sound, vision, spoken, motion):
    # Work in 50 ms windows. Glue syllables, preserve a reaction after each phrase.
    envelope = np.maximum(voice,sound)
    idx = np.flatnonzero(envelope > max(160,np.percentile(envelope,15)*3))
    if not len(idx):
        raise ValueError('No audible speech')
    groups = []
    for span in np.split(idx,np.where(np.diff(idx)>13)[0]+1):
        if len(span)<5: continue
        a,b = span[0]/20,(span[-1]+1)/20

        nearby = vision[int(a):int(b)+1]
        text = next((r['text'] for r in nearby if len(r['text'])>=2),'')
        # Whisper times can cover pauses. Use them to resolve OCR near transitions.
        overlaps = [(min(b,y)-max(a,x),v) for x,y,v in spoken if len(v)>=2]
        length,heard = max(overlaps,default=(0,''))
        match = next((r['text'] for r in vision[max(0,int(a)-2):int(b)+5]
                      if r['text'] and similar(r['text'],heard)),None)
        if length>.2 and match and (not text or similar(text,heard) or similar(vision[min(len(vision)-1,int(b))]["text"],heard)): text=match
        if not text: continue
        reaction = max(motion[int(a):int(b)+2],default=0)
        loud = np.mean(voice[span])/(np.mean(envelope[span])+1)
        score = (.35 if match and length>.2 else 0)+.4*reaction+.3*loud+.15*min(1,b-a)+.1*bool(nearby and nearby[0]['text'])+.05
        item = (max(0,a-.21),min(len(voice)/20,b+.56),score,text)
        if groups and similar(groups[-1][0][3],text):
            groups[-1].append(item)
        else: groups.append([item])
    # Keep one prompt and the strongest subsequent response for each exercise.
    best = []
    for group in groups:
        pair = group[:1]
        if len(group)>1: pair.append(max(group[1:],key=lambda c:c[2]+min(3,c[1]-c[0])*.3))
        best.append(pair)
    picked = []
    for group in sorted(best,key=lambda g:sum(c[2] for c in g),reverse=True):
        if any(similar(group[0][3],c[3]) for c in picked): continue
        if sum(b-a for a,b,*_ in picked+group)<=29.8:
            picked.extend(group)
        if sum(b-a for a,b,*_ in picked)>=21: break
    if not picked: raise ValueError('No reliable Mandarin segments. Review source manually.')
    picked.sort()
    return [(round(a*30),round(min(b,picked[i+1][0] if i+1<len(picked) else b)*30),t)
            for i,(a,b,score,t) in enumerate(picked)]

def prompts(screen,work,separate,align):
    # Read the Chinese row below the pinyin, excluding the speaker icon.
    if separate:
        vf='scale=-2:1912,crop=874:70:(iw-ow)*%.2f:496'%align
    else:
        vf='scale=2940:1912,crop=742:60:1098:542'
    run(*FF,'-i',screen,'-vf','fps=1,'+vf,work/'line%06d.png')
    paths=[]
    for p in sorted(work.glob('line*.png')):
        a=np.array(Image.open(p).convert('RGB'))
        bright=np.where((a[:,:,2]>148)&(a[:,:,1]>100))
        if len(bright[1]):
            a[:,:bright[1].min()+round(a.shape[0]*.85)]=[17,27,33]
        Image.fromarray(a).save(p)
        paths.append(p.name)
    (work/'rows.txt').write_text('\n'.join(paths))
    data=run('tesseract','rows.txt','stdout','--tessdata-dir',Path(__file__).parent.resolve(),
             '-l','chi_sim','--psm','7',cwd=work,stderr=sp.DEVNULL).decode()
    return [''.join(re.findall('[一-鿿]',line)) for line in data.split('\f')]

def inspect(screen, camera, work, helper):
    # A phone screen is centered or docked left/right on the dark WebMirror page.
    run(*FF,'-i',screen,'-vf','fps=1,scale=960:-2',work/'f%06d.jpg')
    frames = sorted(work.glob('f*.jpg'))
    if not frames: raise ValueError('No video frames')
    if camera:
        run(*FF,'-i',camera,'-vf','fps=1,scale=240:-2',work/'c%06d.jpg')
    motion,prev = [],None
    for i,p in enumerate(frames):
        im = Image.open(p)
        w,h = im.size
        cam = work/('c%06d.jpg'%(i+1))
        face = Image.open(cam) if cam.exists() else im.crop((w*.46,h*.70,w*.61,h*.97))
        gray = np.array(face.convert('L').resize((48,48)),float)
        motion.append(0 if prev is None else min(1,np.abs(gray-prev).mean()/23))
        prev = gray
        if camera:
            chip = face.copy()
            chip.thumbnail((200,160))
            im.paste(chip,(0,h-chip.height))
            im.save(p)
    vision = []
    for i in range(0,len(frames),24):
        batch = frames[i:i+24]
        try:
            rows = [json.loads(v) for v in run(helper,*batch,timeout=60,stderr=sp.DEVNULL).splitlines()]
            if len(rows)!=len(batch): raise ValueError()
        except (ValueError,sp.SubprocessError):
            rows = [dict(text='',face=[]) for _ in batch]
        vision.extend(rows)
    for i,r in enumerate(vision):
        if i and r['face'] and vision[i-1]['face']:
            motion[i] = min(1,motion[i]*.5+8*sum(abs(a-b) for a,b in zip(r['face'],vision[i-1]['face'])))
    return vision,motion,w,h

def panel(text,roman):
    im=Image.new('RGB',(1080,1920),'#111b21')
    d=ImageDraw.Draw(im)
    def label(x,y,s,size,col,latin=False,width=900):
        path='/System/Library/Fonts/'+('Supplemental/Arial Bold.ttf' if latin else 'STHeiti Medium.ttc')
        while True:
            font=ImageFont.truetype(path,size)
            if d.textlength(s,font=font)<=width: break
            size-=1
            if size<18: raise ValueError('Subtitle requires manual split')
        d.text((x,y),s,font=font,fill=col,anchor='lm',stroke_width=0 if latin else 1)
    accent='#b8f365'
    d.rounded_rectangle((64,58,248,122),32,fill=accent)
    label(89,90,'FR  /  中文',32,'#111b21')
    label(282,90,'用法语学中文，跟我一起读！',52,'white',width=740)
    d.rounded_rectangle((56,1392,1024,1850),35,fill='#20323c')
    label(94,1474,'跟读练习',35,accent)
    label(94,1586,text,54,'white',width=456)
    label(94,1687,roman,34,accent,True,456)
    return np.array(im)

def legacy_mask(a):
    r,g,b=a.astype('int16').transpose(2,0,1)
    lab,n=nd.label(nd.maximum_filter((r>g+1)&(r>b+2),size=7))
    if not n: return np.zeros(r.shape)
    m=nd.binary_fill_holes(lab==1+np.bincount(lab.ravel())[1:].argmax())
    return np.asarray(Image.fromarray(nd.minimum_filter(m,9).astype('uint8')*255).filter(ImageFilter.GaussianBlur(2)))/255

def render(files, meta, cuts, work, helper, aspect):
    separate=len(files)>1
    offsets=meta.get('startOffsetsMs',{})
    pos=meta.get('layout',{}).get('phonePosition') or '50% 50%'
    align={'0%':0,'100%':1}.get(pos.split()[0],.5)
    if not separate and abs(aspect-2940/1912)>.045:
        raise ValueError('Legacy overlay format unsupported. Use multitrack.')
    roman=run(helper,input=''.join(t+'\n' for _,_,t in cuts).encode()).decode().splitlines()
    panels=[panel(t,r) for (_,_,t),r in zip(cuts,roman)]
    selection='+'.join('between(n,%d,%d)'%(a,b-1) for a,b,t in cuts)
    def shift(p): return (offsets.get(p.name,0)-offsets.get('screen.webm',0))/1000
    def input_pipe(p,vf):
        delta=shift(p)
        sync='trim=start=%.6f,setpts=PTS-STARTPTS,'%max(0,-delta)
        if delta>0: sync+='tpad=start_mode=clone:start_duration=%.6f,'%delta
        return sp.Popen(FF+['-i',p,'-an','-vf',sync+"fps=30,tpad=stop_mode=clone:stop_duration=1,select='"+selection+"',"+vf,
            '-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
    vf=('crop=trunc(ih*0.461/2)*2:trunc(ih*0.616/2)*2:(iw-ow)*%.2f:ih*0.086,scale=888:1198'%align
        if separate else 'scale=2940:1912,crop=832:1578:1094:274')
    audio_args=['-i',files[0]]
    filters=[]
    if separate:
        audio_args+=['-i',files[3]]
        ms=round(shift(files[3])*1000)
        filters+=['[1:a]atrim=start=%.6f,asetpts=PTS-STARTPTS,adelay=%d:all=1[mic]'%(max(-ms,0)/1000,max(ms,0)),
                  '[0:a]volume=0.7[tab]','[tab][mic]amix=inputs=2:normalize=0[mix]']
    filters+= [('[mix]' if separate else '[0:a]')+'asplit=%d'%len(cuts)+''.join('[s%d]'%i for i in range(len(cuts)))]
    for i,(a,b,t) in enumerate(cuts):
        filters.append('[s%d]atrim=start=%.6f:end=%.6f,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=%.5f:d=0.015[a%d]'%(i,a/30,b/30,(b-a)/30-.015,i))
    filters.append(''.join('[a%d]'%i for i in range(len(cuts)))+'concat=n=%d:v=0:a=1,loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000[out]'%len(cuts))
    run(*FF,*audio_args,'-filter_complex',';'.join(filters),'-map','[out]',work/'mix.wav')
    output=work/'final.mp4'
    y,x=np.indices((436,450))
    fade=np.clip(np.minimum(np.minimum(x*.6,449-x),y*1.6)/23,0,1)
    def read(pipe,h,w):
        data=pipe.stdout.read(w*h*3)
        if len(data)!=w*h*3: raise ValueError('Truncated video track')
        return np.frombuffer(data,'uint8').reshape(h,w,3)
    with contextlib.ExitStack() as stack:
        def track(p,vf):
            obj=input_pipe(p,vf)
            stack.callback(obj.wait)
            stack.callback(obj.kill)
            return obj
        tab=track(files[0],vf)
        if separate:
            cam,mask=[track(p,'crop=min(iw\\,ih):min(iw\\,ih),scale=450:436') for p in files[1:3]]
        enc=stack.enter_context(sp.Popen(FF+['-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-',
            '-i',work/'mix.wav','-c:a','aac','-b:a','192k','-c:v','libx264','-preset','veryfast','-crf','16',
            '-pix_fmt','yuv420p','-movflags','+faststart',output],stdin=sp.PIPE))
        for (start,end,_),base in zip(cuts,panels):
            for _ in range(start,end):
                out=base.copy()
                if separate:
                    out[164:1362,96:984]=read(tab,1198,888)
                    face=read(cam,436,450)
                    alpha=read(mask,436,450)[:,:,0]/255.
                else:
                    frame=read(tab,1578,832)
                    out[164:1362,96:984]=Image.fromarray(frame[:1000,:748]).resize((888,1198))
                    face=np.array(Image.fromarray(frame[1014:,244:828]).resize((450,436)))
                    alpha=legacy_mask(face)
                bg=out[1414:1850,564:1014]
                bg[:]=bg+(face.astype('int16')-bg)*(alpha*fade)[:,:,None]
                enc.stdin.write(out.tobytes())
    if enc.returncode: raise RuntimeError('Encoding failed')
    streams=json.loads(run('ffprobe','-v','error','-show_streams','-of','json',output))['streams']
    total=sum(b-a for a,b,t in cuts)/30
    if [v['codec_name'] for v in streams]!=['h264','aac'] or any(abs(float(v['duration'])-total)>.15 for v in streams):
        raise ValueError('Output duration or codec mismatch')
    run(*FF,'-xerror','-i',output,'-f','null','-')
    return output

def process(path,cache,output,db):
    from collections import Counter
    key=signature(path)
    if not key: raise ValueError('Missing files')
    files=sources(path)
    meta=json.loads(files[4].read_text()) if len(files)>1 else {}
    if meta.get('partial'): raise ValueError('Interrupted recording')
    helper=cache/'analyse'
    src=Path(__file__).with_name('Analyse.swift')
    if not helper.exists() or helper.stat().st_mtime<src.stat().st_mtime:
        run('swiftc','-module-cache-path',cache/'swift',src,'-o',helper)
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        work=Path(tmp)
        sound=audio(files[0],work/'tab.wav')
        voice=audio(files[3],work/'mic.wav') if meta else sound
        size=min(len(sound),len(voice))
        spoken=transcript(work/'tab.wav',work)
        vision,motion,w,h=inspect(files[0],files[1] if meta else None,work,helper)
        align={'0%':0,'100%':1}.get((meta.get('layout',{}).get('phonePosition') or '50%').split()[0],.5)
        lines=prompts(files[0],work,bool(meta),align)
        for i,row in enumerate(vision):
            candidates=lines[max(0,i-2):i+3]
            counts=Counter(x for x in candidates if 2<=len(x)<=16)
            if counts and counts.most_common()[0][1]>=2:
                row['text']=counts.most_common()[0][0]
        if not any(r['text'] for r in vision):
            raise ValueError('No confirmed on-screen exercise. Review manually.')
        cuts=plan(voice[:size],sound[:size],vision,spoken,motion)
        print('Selected',cuts,flush=True)
        result=render(files,meta,cuts,work,helper,w/h)
        if key!=signature(path): raise ValueError('Recording changed during editing')
        dest=next_export(output, path)
        # Same-volume link is atomic and refuses to replace an existing edit.
        os.link(result,dest)
        db.execute('insert or replace into jobs values(?,?)',(key,str(dest)))
        db.commit()
        print('Saved',dest,flush=True)
        return dest

def discover(folder):
    if not folder.exists(): return []
    return [p for p in folder.glob('bubblegum-*') if p.is_dir() or p.suffix=='.webm']

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('source',nargs='?',type=Path)
    parser.add_argument('--watch',action='store_true')
    parser.add_argument('--cache',type=Path,default=CACHE)
    parser.add_argument('--output',type=Path,default=OUTPUT)
    parser.add_argument('--folder',type=Path,default=SOURCE)
    args=parser.parse_args()
    ensure_histories(Path(__file__).resolve().parent)
    args.cache.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(args.cache/'history.db')
    db.execute('create table if not exists jobs(key text primary key, result text)')
    lock=(args.cache/'running.lock').open('a')
    if args.watch and not (args.cache/'enabled').exists():
        for p in discover(args.folder):
            key=signature(p)
            if key: db.execute('insert or ignore into jobs values(?,?)',(key,'existing'))
        db.commit()
        (args.cache/'enabled').touch()
    previous=set()
    while True:
        current=set()
        for path in discover(args.folder) if args.watch else [args.source]:
            if not path: parser.error('Choose an input file or --watch')
            key=signature(path)
            if not key:
                if args.watch: continue
                raise ValueError('Incomplete recording')
            current.add(key)
            if args.watch and key not in previous: continue
            fcntl.flock(lock,fcntl.LOCK_EX)
            try:
                row=db.execute('select result from jobs where key=?',(key,)).fetchone()
                if row and (args.watch or Path(row[0]).is_file()):
                    if not args.watch: print('Already exported',row[0])
                    continue
                dest=process(path,args.cache,args.output,db)
                if args.watch:
                    sp.run(['osascript','-e',f'display notification "{dest.name}" with title "RedNote Studio"'])
            except Exception as error:
                if not args.watch: raise
                print(path.name,error,flush=True)
                db.execute('insert or replace into jobs values(?,?)',(key,'review'))
                db.commit()
            finally: fcntl.flock(lock,fcntl.LOCK_UN)
        if not args.watch: break
        previous=current
        time.sleep(12)

if __name__=='__main__': main()
