# /// script
# requires-python = "==3.12.*"
# dependencies = ["kokoro>=0.9.4","torch==2.6.0","soundfile","numpy","en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"]
# ///
"""Speak the answers in src/data/speaking.json, the conversations in talk.json, and the same for kannada.json and casual.json.
Writes public/media/<m|f>/speaking/<id>.m4a and <id>_slow.m4a, or public/media/<m|f>/talk/<id>-<turn><a|b>.m4a.
In a conversation the learner (b) has the chosen voice and the other person (a) has the other one.
Usage: VOICE=m|f speaking.py speaking|talk|kannada|casual [ids...] (default: all)"""
import json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf
from kokoro import KPipeline
root=os.path.abspath(os.path.join(os.path.dirname(__file__),".."))
KIND=sys.argv[1]; T=json.load(open(f"{root}/src/data/{KIND}.json")); want=[int(a) for a in sys.argv[2:]]
V=os.environ.get("VOICE","m"); O={"m":"f","f":"m"}[V]; NAME={"m":"am_fenrir","f":"af_heart"}
out=f"{root}/public/media/{V}/{KIND}"; os.makedirs(out,exist_ok=True)
if KIND in ("talk","casual"): jobs=[(c["id"],f"{c['id']}-{n}{w}",t,v,False) for c in T for n,l in enumerate(c["lines"],1) for w,t,v in (("a",l[0],O),("b",l[1],V))]
else: jobs=[(s["id"],str(s["id"]),s.get("speak",s["right"]),V,True) for t in T for s in t["items"]]
pipe=KPipeline(lang_code="a",repo_id="hexgrad/Kokoro-82M")
with tempfile.TemporaryDirectory() as tmp:
    for i,name,text,v,slow in jobs:
        if want and i not in want: continue
        text=text if text[-1] in ".?!," else text+"."; r=list(pipe(text.replace("’","'").replace("“",'"').replace("”",'"'),voice=NAME[v],speed=1.0))
        a=np.concatenate([x.audio.numpy() for x in r]); k=np.where(np.abs(a)>0.008)[0]
        sf.write(f"{tmp}/a.wav",a[max(0,k[0]-1200):k[-1]+2400],24000)
        for f,pre in ((name,""),(name+"_slow","atempo=.78,"))[:2 if slow else 1]:
            subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"{tmp}/a.wav","-af",pre+"loudnorm=I=-16:TP=-1.5","-ar","44100","-c:a","aac","-b:a","64k",f"{out}/{f}.m4a"],check=True)
        print(name," ".join(x.phonemes for x in r),flush=True)
