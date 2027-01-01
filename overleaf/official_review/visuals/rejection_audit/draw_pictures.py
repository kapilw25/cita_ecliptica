"""Draws the four pictures of rejection_audit.md. CPU-only.
    venv_CITA/bin/python -I overleaf/official_review/visuals/rejection_audit/draw_pictures.py
"""
import html,subprocess,glob,os,sys
from PIL import Image,ImageChops
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import review_codes as codes
OUT=os.path.dirname(os.path.abspath(__file__)); CH=sorted(glob.glob('/root/.cache/ms-playwright/chromium-*/chrome-linux*/chrome'))[-1]
CSS='''*{box-sizing:border-box}body{margin:0;padding:34px 40px;background:#fff;color:#191919;font:21px/1.35 "DejaVu Sans","Noto Color Emoji",sans-serif}
h1{font-size:36px;line-height:1.15;margin:0 0 6px}p{margin:0 0 20px;color:#666;font-size:20px}b{font-weight:700}
table{border-collapse:collapse;width:100%}th{font-size:18px;color:#666;text-align:left;font-weight:400;padding:8px 12px;border-bottom:2px solid #c2c2c2}
td{padding:13px 12px;border-bottom:1px solid #e7e7e7;vertical-align:middle}.n{font-size:17px;color:#666}
.key{display:flex;gap:30px;font-size:19px;margin:0 0 16px;flex-wrap:wrap}.key i{display:inline-block;width:20px;height:20px;border-radius:4px;vertical-align:-3px;margin-right:8px}'''
def shoot(name,body,w,h):
    p=f'{OUT}/{name}'; open(p+'.html','w').write(f'<!doctype html><meta charset=utf-8><style>{CSS}</style><body>{body}')
    subprocess.run([CH,'--headless','--no-sandbox','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=1.5',f'--window-size={w},{h}',f'--screenshot={p}.png','file://'+p+'.html'],check=True,capture_output=True,timeout=50)
    im=Image.open(p+'.png').convert('RGB'); box=ImageChops.difference(im,Image.new('RGB',im.size,'#fff')).getbbox()
    assert box[3]<im.size[1]-150,('clipped',name,box,im.size)
    im.crop((0,0,im.size[0],box[3]+45)).save(p+'.png',optimize=True); os.remove(p+'.html')
rows=codes.run(); R='#dc3c3d'; B='#257de0'
# 1 ranked risks
risks=[('🔴','So what? No tool to use','Our trained switch refuses 96 of 100 safe questions','7 of 14 papers','Rebuttal'),
('🔴','Not new enough','We wrote: the algebra is elementary','7 of 14 papers','Rebuttal'),
('🔴','Your best grader disagrees','Abstract: it nearly vanishes. Best grader: 0.38 to 0.47 on one new rule pair','3 of 14 papers','By Jan 5'),
('🔴','Was it only your own bug?','0 of 196 public models meet all our bug criteria','Bench2Evidence','Rebuttal'),
('🟠','Hard to read','48 extra tables in the appendix','March reviewers','Partly, by Jan 5'),
('🟠','Who chose these test rules?','We chose all ten groups, and fully tested two','4 of 14 papers','Rebuttal'),
('🟠','Needs 10× to 30× speed','Normal speed: switch 0.00 to 0.07. At 30×: 0.47 to 0.51','Bench2Evidence, MATH4AI','Rebuttal'),
('🟡','Small models only','Two-rule switch trained on 8B models or smaller','5 of 14 papers','Needs GPU'),
('🟡','Few people checked','Three raters, and 368 of 400 answers are refusals','2 of 14 papers','Needs raters'),
('🟡','Short, scripted chats','No tools, and the turns are written in advance','2 of 14 papers','Needs GPU')]
b='<h1>Why SwiPO can still be turned down</h1><p>10 risks, biggest first. The order is a judgment, not a measurement.</p><table><tr><th></th><th>A reviewer may say</th><th>What our paper shows</th><th>Who heard it before</th><th>Fix when</th></tr>'
for i,(c,a,f,w,x) in enumerate(risks,1): b+=f'<tr><td style="white-space:nowrap">{c} <b>{i}</b></td><td style="width:330px"><b>{html.escape(a)}</b></td><td>{html.escape(f)}</td><td style="width:215px">{w}</td><td style="width:185px">{x}</td></tr>'
shoot('01_risks',b+'</table><p style="margin-top:14px">"7 of 14 papers" = papers turned down with this problem still open. 🔴 big  🟠 medium  🟡 small</p>',1400,1400)
# 2 reasons: open at rejection vs accepted anyway
b='<h1>Almost every paper hears the same complaints</h1><p>What hurts is a complaint still open at the end. Hand-picked papers: examples, not odds.</p>'
b+=f'<div class=key><span><i style="background:{R}"></i>Turned down, complaint still open (of 14)</span><span><i style="background:{B}"></i>Accepted, same complaint raised (of 13)</span></div><table>'
for th,name,kk,rr,aa in sorted(rows,key=lambda r:(-r[2],-r[3])):
    bar=lambda v,c:f'<div style="display:flex;align-items:center;height:22px;margin:2px 0"><div style="width:{v*52}px;height:18px;background:{c};border-radius:0 4px 4px 0"></div><span style="margin-left:9px;font-size:18px">{v}</span></div>'
    b+=f'<tr><td style="width:480px;padding:7px 12px"><b>{name}</b></td><td style="padding:7px 0;border-left:2px solid #c2c2c2">{bar(kk,R)}{bar(aa,B)}</td></tr>'
shoot('02_reasons',b+'</table>',1300,1450)
# 3 grid
ths=[r[0] for r in sorted(rows,key=lambda r:(-r[2],-r[3]))]
ps=sorted(codes.P,key=lambda p:(p[3]!='rej',not p[2].startswith('OURS')))
b='<h1>Every paper, every complaint</h1><p>Each mark has a word-for-word quote from a review, checked by a script.</p>'
b+='<div class=key><span>❌ turned down, still open</span><span><i style="background:#c2c2c2;border-radius:50%"></i>raised by a reviewer</span></div><table style="font-size:17px"><tr><th></th>'
for th in ths: b+=f'<th style="height:250px;vertical-align:bottom;padding:4px;width:58px;color:#191919"><div style="writing-mode:vertical-rl;transform:rotate(180deg);font-size:17px">{codes.T[th]}</div></th>'
b+='</tr>'; last=None
for k,g,t,res,c in ps:
    if res!=last: b+=f'<tr><td colspan={len(ths)+1} style="background:#f3f3f3;padding:7px 12px"><b>{"❌ Turned down (14)" if res=="rej" else "✅ Accepted (13)"}</b></td></tr>'; last=res
    o=t.startswith('OURS'); b+=f'<tr{" style=background:#fff6d8" if o else ""}><td style="padding:5px 12px;white-space:nowrap">{"<b>⭐ "+t.replace("OURS: ","Ours: ")+"</b>" if o else t}</td>'
    for th in ths:
        v=c.get(th,('',))[0]; b+='<td style="padding:5px;text-align:center">'+('❌' if v=='K' else '<span style="display:inline-block;width:15px;height:15px;border-radius:50%;background:#a9a9a9"></span>' if v else '')+'</td>'
    b+='</tr>'
shoot('03_grid',b+'</table>',1300,1800)
# 4 answered complaints and next steps
G='#0aac23';Y='#fbb315';X='#c2c2c2'
sq=''.join(f'<span style="display:inline-block;width:30px;height:30px;border-radius:5px;margin:0 5px 5px 0;background:{c}"></span>' for c in [G]*29+[Y]+[X]*2)
saved=[('Policy-invariant judges','Bigger grader, third test set, open data'),('Ruler and Judge','A third dataset and the code'),('Evaluation knowledge','More experiments, graders explained'),('Enforcing axioms','One more theorem'),('CultureRed','A small check of the grader'),('SudoBench','Stricter score, second topic, new test'),('OffTopicEval','Public dataset, clearer reason')]
todo=[('📅 By Tue Jan 5','Upload the corrected answers PDF'),('📅 By Tue Jan 5','Upload the new data and code zips'),('📅 By Tue Jan 5','Fix the sentence our best grader disagrees with'),('📅 By Thu Jan 7','Contributor form and all author profiles'),('💬 Reply to reviewers','Say in one line what a team can do with this'),('💬 Reply to reviewers','Say in one line what nobody showed before'),('💬 Reply to reviewers','Bring one new experiment, not only words')]
tb=lambda r:'<table>'+''.join(f'<tr><td style="padding:9px 8px;width:45%"><b>{a}</b></td><td style="padding:9px 8px">{b}</td></tr>' for a,b in r)+'</table>'
b=f'<h1>29 of 32 old complaints are answered</h1><p>Next comes our reply. 7 of 10 accepted papers settled complaints in theirs.</p><div style="font-size:24px;margin:0 0 10px"><b>March complaints: 32</b></div><div>{sq}</div><div class=key style="margin-top:6px"><span><i style="background:{G}"></i>29 answered</span><span><i style="background:{Y}"></i>1 partly (model sizes)</span><span><i style="background:{X}"></i>2 dropped on purpose</span></div>'
b+=f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:44px;margin-top:22px"><div><div style="font-size:24px"><b>✅ What those 7 added</b></div>{tb(saved)}</div><div><div style="font-size:24px"><b>🛠️ What we do next</b></div>{tb(todo)}</div></div>'
shoot('04_plan',b,1400,1300)
