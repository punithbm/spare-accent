# /// script
# requires-python = "==3.12.*"
# dependencies = ["faster-whisper","numpy"]
# ///
"""Transcribe the clips with Whisper and list the ones that were not understood as written.
Usage: VOICE=m|f check_voice.py [days...]"""
import json, os, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
root=os.path.abspath(os.path.join(os.path.dirname(__file__),".."))
L=json.load(open(f"{root}/src/data/lessons.json")); want=[int(a) for a in sys.argv[1:]]; V=os.environ.get("VOICE","m")
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=3)
def load(f):
    r=subprocess.run(["ffmpeg","-loglevel","error","-i",f,"-ar","16000","-ac","1","-f","f32le","-"],capture_output=True,check=True).stdout
    return np.pad(np.frombuffer(r,np.float32),(4800,8000))
norm=lambda s:re.sub(r"[^a-z0-9 ]","",s.lower().replace("’","'").replace("-"," ")).split()
for l in L:
    if want and l["n"] not in want: continue
    for k in ("word_slow","word","line_slow","line","tip"):
        segs,_=m.transcribe(load(f"{root}/studio/voice/{V}/{l['n']}/{k}.wav"),language="en",beam_size=5)
        got=" ".join(s.text.strip() for s in segs); exp=l["word"] if k.startswith("word") else l["line"] if k.startswith("line") else l["tip"]
        if norm(got)!=norm(exp): print(f"{l['n']:>2} {k:9} want: {exp} | heard: {got}",flush=True)
    print(l["n"],"checked",flush=True)
