"""Waiter's hand lays the envelope: Wan 2.2 with fixed first and last frame (API format). Usage: messenger.py ../fable/komande.json OUTDIR [seed]
The two frames (table/table_frames.py) must lie in ComfyUI's output\\wedding1 folder."""
import json, sys, os
from make_workflows import wf
d=json.load(open(sys.argv[1])); out=sys.argv[2]; seed=int(sys.argv[3]) if len(sys.argv)>3 else 270701; J={j['id']:j for j in d['wan']}; P=J['dostava-proba']; os.makedirs(out,exist_ok=True)
for i,j in J.items():
    g=wf(j['sirina'],j['visina'],j['kadrova'],seed,f"{i}-{seed}"); g['8']['inputs']['text']=P['prompt']; g['9']['inputs']['text']=P['negativ'].split(' (uz ')[0]
    g['11']['inputs']['image']='wedding1/dostava-prvi.png [output]'; g['21']={"class_type":"LoadImage","inputs":{"image":'wedding1/dostava-poslednji.png [output]'}}
    g['22']={"class_type":"ImageScale","inputs":{**g['12']['inputs'],"image":["21",0]}}; g['13']['inputs']['end_image']=["22",0]
    g['23']={"class_type":"WishberryOslobodi","inputs":{"conditioning":["13",0]}}
    for n in ('14','15'): g[n]['inputs']['positive']=["23",0]
    json.dump(g,open(f"{out}/{i}-{seed}.json","w"),indent=1); print(i,seed)
