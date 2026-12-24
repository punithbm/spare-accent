# /// script
# requires-python = "==3.12.*"
# dependencies = ["kokoro>=0.9.4","torch==2.6.0","soundfile","numpy","en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"]
# ///
"""Speak every lesson with Kokoro. Writes studio/voice/<m|f>/<n>/<clip>.wav and phonemes.json.
Usage: VOICE=m|f voice.py [days...] (default: all days that have no clips yet)"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from kokoro import KPipeline
root=os.path.abspath(os.path.join(os.path.dirname(__file__),".."))
L=json.load(open(f"{root}/src/data/lessons.json"))
want=[int(a) for a in sys.argv[1:]]
V=os.environ.get("VOICE","m"); NAME={"m":"am_fenrir","f":"af_heart"}.get(V,V)
pipe=KPipeline(lang_code="a",repo_id="hexgrad/Kokoro-82M")
plain=lambda s:s.replace("’","'").replace("“",'"').replace("”",'"')
def trim(a):
    i=np.where(np.abs(a)>0.008)[0]
    return a[max(0,i[0]-1200):i[-1]+2400]
def stretch(src,dst,tempo):
    # Kokoro's own slow speeds add a stray "uh" before single words, so slow clips are the normal ones stretched.
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",src,"-af",f"atempo={tempo}",dst],check=True)
def speak(text,speed):
    r=list(pipe(text,voice=NAME,speed=speed))
    return trim(np.concatenate([x.audio.numpy() for x in r]))," ".join(x.phonemes for x in r)
for l in L:
    d=f"{root}/studio/voice/{V}/{l['n']}"
    if want and l["n"] not in want: continue
    if not want and os.path.exists(f"{d}/end.wav"): continue
    os.makedirs(d,exist_ok=True)
    w=plain(l.get("say_word",l["word"])); w=w if w[-1] in ".?" else w+"."
    s=plain(l.get("say_line",l["line"]))
    end="Nice work. See you tomorrow." if l["n"]<len(L) else "That's all thirty. Go back to day one and hear the difference."
    clips={"intro":(f"Day {l['n']}. {l['name']}.",1.0),"word":(w,.95),"tip":(plain(l["tip"]),1.0),
           "turn":("Your turn.",1.0),"line":(s,1.0),"end":(end,1.0)}
    if V=="m" and "male_word" in l: clips["word"]=tuple(l["male_word"])
    q={}
    for k,(t,v) in clips.items():
        if k=="word" and l.get("apart"):  # say each word of a pair on its own
            r=[speak(x.strip()+".",v) for x in l["word"].split(",")]
            a=np.concatenate([r[0][0],np.zeros(4800,np.float32),r[1][0]]); p=" ".join(x[1] for x in r)
        else: a,p=speak(t,v)
        sf.write(f"{d}/{k}.wav",a,24000)
        q[k]={"text":t,"ph":p,"sec":round(len(a)/24000,2)}
    stretch(f"{d}/word.wav",f"{d}/word_slow.wav",.7); stretch(f"{d}/line.wav",f"{d}/line_slow.wav",.78)
    json.dump(q,open(f"{d}/phonemes.json","w"),ensure_ascii=False,indent=1)
    print(l["n"],q["word"]["ph"],"|",q["line"]["ph"],"| tip",q["tip"]["sec"],"s | word",q["word"]["sec"],flush=True)
