# /// script
# requires-python = "==3.12.*"
# dependencies = ["faster-whisper","numpy"]
# ///
"""Transcribe the clips with Whisper and list the ones that were not understood as written.
Usage: VOICE=m|f check_voice.py [days...], or check_voice.py speaking|talk|kannada|casual for those pages"""
import json, os, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
root=os.path.abspath(os.path.join(os.path.dirname(__file__),".."))
L=json.load(open(f"{root}/src/data/lessons.json")); SPEAK=sys.argv[1:] in (["speaking"],["talk"],["kannada"],["casual"]); want=[] if SPEAK else [int(a) for a in sys.argv[1:]]; V=os.environ.get("VOICE","m")
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=3)
def load(f):
    r=subprocess.run(["ffmpeg","-loglevel","error","-i",f,"-ar","16000","-ac","1","-f","f32le","-"],capture_output=True,check=True).stdout
    return np.pad(np.frombuffer(r,np.float32),(4800,8000))
norm=lambda s:re.sub(r"[^a-z0-9 ]","",s.lower().replace("’","'").replace("-"," ")).split()
if SPEAK:
    kind=sys.argv[1]; D=json.load(open(f"{root}/src/data/{kind}.json"))
    if kind in ("talk","casual"): clips=[(f"{c['id']}-{n}{w}",t) for c in D for n,l in enumerate(c["lines"],1) for w,t in zip("ab",l)]
    else: clips=[(f"{s['id']}{k}",s["right"]) for t in D for s in t["items"] for k in ("","_slow")]
    for f,text in clips:
        got=" ".join(x.text.strip() for x in m.transcribe(load(f"{root}/public/media/{V}/{kind}/{f}.m4a"),language="en",beam_size=5)[0])
        if norm(got)!=norm(text): print(f"{f} want: {text} | heard: {got}",flush=True)
    print(kind,"checked"); sys.exit()
for l in L:
    if want and l["n"] not in want: continue
    for k in ("word_slow","word","line_slow","line","tip"):
        segs,_=m.transcribe(load(f"{root}/studio/voice/{V}/{l['n']}/{k}.wav"),language="en",beam_size=5)
        got=" ".join(s.text.strip() for s in segs); exp=l["word"] if k.startswith("word") else l["line"] if k.startswith("line") else l["tip"]
        if norm(got)!=norm(exp): print(f"{l['n']:>2} {k:9} want: {exp} | heard: {got}",flush=True)
    print(l["n"],"checked",flush=True)
