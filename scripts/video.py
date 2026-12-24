# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy","pillow","soundfile"]
# ///
"""Cut each lesson into a 60 second vertical video.
Writes studio/out/<male|female>/day-<nn>.mp4 (1080x1920, for Instagram and YouTube) and
public/media/<m|f>/<n>/ (720p video, poster, captions and the clips the site plays).
Usage: VOICE=m|f video.py [days...]"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw
root=os.path.abspath(os.path.join(os.path.dirname(__file__),".."))
L=json.load(open(f"{root}/src/data/lessons.json")); want=[int(a) for a in sys.argv[1:]]
V=os.environ.get("VOICE","m"); OUT=f"{root}/studio/out/"+{"m":"male","f":"female"}[V]
SR,FPS,W,H,T=24000,30,1080,1920,60
X0,X1,Y0,Y1=80,960,1390,1510
NAVY,YEL,RED,WHITE=(27,20,54),(255,194,26),(212,46,18),(255,255,255)
COL={"hear":((212,207,224),NAVY),"shape":((222,163,0),NAVY),"listen":((74,65,110),WHITE),"turn":((74,65,110),YEL)}
def fit(items,start,end,lead):
    """items: (clip, state, weight of the silence after it). Spread the silence to fill start..end."""
    free=end-start-lead-sum(c[0] for c in items); assert free>0,(start,free)
    tot=sum(c[3] for c in items); t=start+lead; out=[]
    for d,k,s,w in items:
        g=free*w/tot; out.append((t,d,k,s,g)); t+=d+g
    return out
def bars(base,color,peaks):
    im=Image.fromarray(base); d=ImageDraw.Draw(im); n=len(peaks); step=(X1-X0)/n; m=(Y0+Y1)/2
    for i,p in enumerate(peaks):
        h=max(7,p*(Y1-Y0)/2); x=X0+i*step
        d.rounded_rectangle([x,m-h,x+step*.5,m+h],radius=step*.25,fill=color)
    return np.array(im)
def track(base,color):
    im=Image.fromarray(base); m=(Y0+Y1)//2
    ImageDraw.Draw(im).rounded_rectangle([X0,m-14,X1,m+14],radius=14,fill=color); return np.array(im)
def make(l):
    n=l["n"]; v=f"{root}/studio/voice/{V}/{n}"; st=f"{root}/studio/stills/{n}"
    A={k:sf.read(f"{v}/{k}.wav",dtype="float32")[0] for k in("intro","word_slow","word","tip","turn","line_slow","line","end")}
    D=lambda k:len(A[k])/SR
    c=lambda k,s,w:(D(k),k,s,w)
    hear=fit([c("intro","hear",1),c("word_slow","hear",1.2),c("word","hear",1.2),c("word_slow","hear",1.2),c("word","hear",.8)],0,10,.4)
    shape=fit([c("tip","shape",1),c("word_slow","shape",1),c("word_slow","shape",1),c("word","shape",.8)],10,25,.5)
    seq=["word_slow","word","line_slow","line_slow","line","line"]
    say=fit([c("turn","word_listen",.35)]+[c(k,k.split("_")[0]+"_listen",1+1.15*D(k)) for k in seq],25,60-D("end")-1.2,.4)
    end=[(60-D("end")-.8,D("end"),"end","end",.8)]
    audio=np.zeros(T*SR,np.float32); segs=[]  # segs: start, end, still, meter kind, clip
    def put(a,t):
        i=int(t*SR); a=a[:len(audio)-i]; audio[i:i+len(a)]+=a
    blip=np.sin(2*np.pi*660*np.arange(int(.09*SR))/SR)*np.hanning(int(.09*SR))*.12
    for t,d,k,s,g in hear+shape+say+end:
        put(A[k],t); segs.append((t,t+d,s,"listen" if s.endswith("listen") else s,k))
        if s.endswith("listen") and k!="turn":
            put(blip.astype(np.float32),t+d+.25); segs.append((t+d+.25,t+d+g-.15,s.replace("listen","turn"),"turn",None))
    img={s:np.array(Image.open(f"{st}/{s}.png").convert("RGB")) for s in{x[2] for x in segs}}
    ready=[]
    for a,b,s,m,k in segs:
        base=img[s]
        if m=="end": ready.append((base,base))
        elif m=="turn": ready.append((track(base,COL[m][0]),track(base,COL[m][1])))
        else:
            q=np.array([np.abs(z).max() for z in np.array_split(A[k],44)]); q=q/q.max()
            ready.append((bars(base,COL[m][0],q),bars(base,COL[m][1],q)))
    os.makedirs(OUT,exist_ok=True); pub=f"{root}/public/media/{V}/{n}"; os.makedirs(pub,exist_ok=True)
    wav=f"{v}/mix.wav"; sf.write(wav,audio,SR); hd=f"{OUT}/day-{n:02d}.mp4"
    au=["-af","loudnorm=I=-15:TP=-1.5","-ar","48000","-c:a","aac","-b:a"]
    ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",wav,
      "-filter_complex","[0:v]split[a][b];[b]scale=720:-2[c]",
      "-map","[a]","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",*au,"160k","-t","60","-movflags","+faststart",hd+".tmp.mp4",
      "-map","[c]","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","26","-pix_fmt","yuv420p",*au,"80k","-t","60","-movflags","+faststart",pub+"/video.tmp.mp4"],stdin=subprocess.PIPE)
    prev=None; cur=0; poster=None
    for f in range(T*FPS):
        t=f/FPS
        while cur+1<len(segs) and t>=segs[cur+1][0]-(.12 if segs[cur+1][2]!=segs[cur][2] else 0): cur+=1
        a,b,s,m,k=segs[cur]; lo,hi=ready[cur]; fr=lo.copy()
        x=int(X0+(X1-X0)*min(1,max(0,(t-a)/(b-a)))); fr[Y0:Y1+1,X0:x]=hi[Y0:Y1+1,X0:x]
        x=int(W*(t+1/FPS)/T); fr[:18,:x]=RED if s in("hear","shape","end") else YEL
        if poster is None and cur==2: poster=fr
        if prev is not None and prev[1]!=s: fade=[prev[0],0]
        elif f==0: fade=None
        prev=(fr,s)
        if fade:
            fade[1]+=1; u=fade[1]/5
            if u<1: fr=(fade[0]*(1-u)+fr*u).astype(np.uint8)
            else: fade=None
        ff.stdin.write(fr.tobytes())
    ff.stdin.close(); assert ff.wait()==0
    os.replace(hd+".tmp.mp4",hd); os.replace(pub+"/video.tmp.mp4",pub+"/video.mp4")
    Image.fromarray(poster).resize((720,1280),Image.LANCZOS).save(pub+"/poster.jpg",quality=82)
    for k in("word_slow","word","line_slow","line"):
        subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"{v}/{k}.wav","-af","loudnorm=I=-16:TP=-1.5","-ar","44100","-c:a","aac","-b:a","64k",f"{pub}/{k}.m4a"],check=True)
    ts=lambda t:f"00:{int(t//60):02d}:{t%60:06.3f}"
    say_text={"intro":f"Day {n}. {l['name']}.","word_slow":l["word"],"word":l["word"],"tip":l["tip"],"turn":"Your turn.","line_slow":l["line"],"line":l["line"],
              "end":"Nice work. See you tomorrow." if n<len(L) else "That’s all thirty. Go back to day one and hear the difference."}
    with open(pub+"/captions.vtt","w") as f:
        f.write("WEBVTT\n\n"+"\n".join(f"{ts(a)} --> {ts(min(b,60))}\n{say_text[k] if k else '(your turn)'}\n" for a,b,s,m,k in segs))
    print(n,"done",flush=True)
for l in L:
    if not want or l["n"] in want: make(l)
