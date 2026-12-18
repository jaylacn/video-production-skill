#!/usr/bin/env python3
"""Populate the video-production selection desk template with an episode's SRT and media."""
import argparse, base64, json, re, subprocess, zipfile
from pathlib import Path

ap=argparse.ArgumentParser()
ap.add_argument('--episode',required=True)
ap.add_argument('--folder',type=Path,required=True)
ap.add_argument('--output',type=Path,required=True)
ap.add_argument('--candidates',type=Path,help='Optional JSON: caption number -> list of filename prefixes')
ap.add_argument('--prefill',action='store_true',help='Preselect candidate clips and source ranges for review')
a=ap.parse_args()
template=Path(__file__).resolve().parent.parent/'assets/selection-desk-template.html'
s=template.read_text()
blocks=[b.strip().splitlines() for b in re.split(r'\n\s*\n',(a.folder/'subtitles.srt').read_text()) if b.strip()]
media=[]
for p in sorted(a.folder.iterdir()):
 if p.suffix.lower() not in ('.mp4','.mov','.jpeg','.jpg','.png','.m4a'):continue
 q=subprocess.run(['ffprobe','-v','error','-show_entries','stream=width,height','-show_entries','format=duration','-of','json',str(p)],capture_output=True,text=True,check=True)
 j=json.loads(q.stdout);v=j.get('streams',[{}])[0];d=float(j.get('format',{}).get('duration',0) or 0)
 typ='img' if p.suffix.lower() in ('.jpeg','.jpg','.png') else 'audio' if p.suffix.lower()=='.m4a' else 'video'
 info=(f"{v.get('width',0)} × {v.get('height',0)}"+(f" · {d:.2f} 秒" if d else '')) if typ!='audio' else f'{d:.2f} 秒'
 media.append({'name':p.name,'path':str(p),'url':p.as_uri(),'type':typ,'info':info,'duration':d or None})
match=json.loads(a.candidates.read_text()) if a.candidates else {}
rows=[]
for i,b in enumerate(blocks,1):
 names=match.get(str(i),[])
 ids=[k for k,m in enumerate(media) if any(m['name'].startswith(n) for n in names)]
 rows.append({'time':b[1].replace(',','.').replace(' --> ','—'),'text':''.join(b[2:]),'candidates':ids})
with zipfile.ZipFile(a.folder/(a.episode+'.xlsx')) as z:parts={n:base64.b64encode(z.read(n)).decode() for n in z.namelist()}
data={'rows':rows,'media':media,'parts':parts,'folder':str(a.folder)}
if a.prefill:
 choices={}
 def sec(v):
  h,m,s=v.split(':');return int(h)*3600+int(m)*60+float(s)
 for i,row in enumerate(rows):
  span=round((sec(row['time'].split('—')[1])-sec(row['time'].split('—')[0]))*1000)
  clips=[];remaining=span
  for index in row['candidates']:
   file=media[index];cap=max(0,round(file['duration']*1000)-200)
   use=min(cap,remaining)
   if use<=0:continue
   clips.append({'file':index,'path':file['path'],'mode':'in','ms':use,'start':0.2,'end':round(0.2+use/1000,3)})
   remaining-=use
   if remaining<=0:break
  if remaining>0 and clips:
   # Add a second pass over a source when the footage is shorter than the speech.
   index=row['candidates'][-1];file=media[index]
   if round(file['duration']*1000)>=remaining:
    clips.append({'file':index,'path':file['path'],'mode':'in','ms':remaining,'start':0,'end':round(remaining/1000,3)})
    remaining=0
  if clips and remaining==0:choices[str(i)]={'clips':clips}
 data['default_choices']=choices
 print('prefilled',len(choices),'of',len(rows))
assert s.count('__SELECTION_DATA__')==1
s=s.replace('__SELECTION_DATA__',json.dumps(data,ensure_ascii=False).replace('</','<\\/'))
s=s.replace('__EPISODE__',a.episode).replace('__STORAGE_KEY__','selection-desk-'+a.episode+'-v1')
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(s)
print(a.output,len(rows),len(media))
