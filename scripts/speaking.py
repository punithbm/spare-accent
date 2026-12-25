# /// script
# requires-python = "==3.12.*"
# dependencies = ["kokoro>=0.9.4","torch==2.6.0","soundfile","numpy","en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"]
# ///
"""Speak the answers in src/data/speaking.json. Writes public/media/<m|f>/speaking/<id>.m4a and <id>_slow.m4a.
Usage: VOICE=m|f speaking.py [ids...] (default: all)"""
import json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf
from kokoro import KPipeline
root=os.path.abspath(os.path.join(os.path.dirname(__file__),".."))
T=json.load(open(f"{root}/src/data/speaking.json")); want=[int(a) for a in sys.argv[1:]]
V=os.environ.get("VOICE","m"); out=f"{root}/public/media/{V}/speaking"; os.makedirs(out,exist_ok=True)
pipe=KPipeline(lang_code="a",repo_id="hexgrad/Kokoro-82M")
with tempfile.TemporaryDirectory() as tmp:
    for s in (s for t in T for s in t["items"]):
        if want and s["id"] not in want: continue
        r=list(pipe(s["right"].replace("’","'"),voice={"m":"am_fenrir","f":"af_heart"}[V],speed=1.0))
        a=np.concatenate([x.audio.numpy() for x in r]); i=np.where(np.abs(a)>0.008)[0]
        sf.write(f"{tmp}/a.wav",a[max(0,i[0]-1200):i[-1]+2400],24000)
        for name,pre in ((s["id"],""),(f"{s['id']}_slow","atempo=.78,")):
            subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"{tmp}/a.wav","-af",pre+"loudnorm=I=-16:TP=-1.5","-ar","44100","-c:a","aac","-b:a","64k",f"{out}/{name}.m4a"],check=True)
        print(s["id"]," ".join(x.phonemes for x in r),flush=True)
