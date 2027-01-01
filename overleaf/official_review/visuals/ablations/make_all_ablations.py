"""All knobs of the paper on one page, plus the GPU tasks that are still open (list OPEN; empty it when their results land). CPU, needs chromium.
    python3 -I overleaf/official_review/visuals/ablations/make_all_ablations.py
"""
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEIGHT = 2040  # page height in pixels; raise it when a row is added
B=[("🤖","The robot","#1565c0","#eaf2fc",[
 ("📏","Robot size","Qwen3: 0.6B|4B|8B|14B|Llama 70B, prompted","After SFT the switch shrinks at every size",6,"Figure 3"),
 ("👪","Robot family","Llama|Qwen2.5|Qwen3|Mistral","Two rules beat one on Llama, Qwen3 and Mistral",6,"Figure 3")]),
("🏫","The lessons","#1b7f3b","#e9f6ec",[
 ("🎓","Teaching method","SFT|DPO|PPO|GRPO|SimPO|KTO|SwiPO","After SFT, no method opens a real switch with one rule",3,"Table 2"),
 ("🔢","How many rules","1|2|4|8","Two rules open the switch. More rules widen it",3,"Figure 3"),
 ("🔥","Learning speed","1×|3×|10×|30×|100×","Opens at 10×, biggest at 30×",3,"Figure 3"),
 ("📝","What rules say","safety|office notes|writing styles|one wording","Even silly notes open a switch of their own",1,"Table 1"),
 ("⚓","Anchor strength","0|1×|10×|100×|1000×","Works without it. Too much breaks the robot",2,"text"),
 ("🎲","Luck","3 seeds|new start|new data order","Same story again",2,"Table 1")]),
("🧪","The exam","#b26a00","#fff5e3",[
 ("🔌","Putting parts together","last part only|all parts","Missing parts fake a switch",1,"Table 2"),
 ("⚖️","Who gives marks","word counter|4 AI judges|Llama Guard|3 people","The word counter fakes a switch",4,"Table 2"),
 ("🌡️","Answer style","greedy|0.3|0.7|3 resamples","Changes a gap by 0.08 at most",0,"Table 3"),
 ("🔀","Swapped question","rule only|unrelated question","Trained switch fires even on unrelated questions",3,"Table 3")]),
("🌍","The real world","#8e24aa","#f7ebfa",[
 ("🗣️","Languages","Spanish|German|Thai","The switch survives",4,"Figure 4"),
 ("💬","Long chats","up to 10 turns|user objects","Wears down by turn ten",4,"Figure 4"),
 ("🆕","New rules","5 rule pairs never seen","Keeps part on 3 safety pairs, little on 2 others. Prompting works",1,"Figure 4"),
 ("🛡️","Attacks","3 jailbreaks|user says the opposite","Jailbreaks barely move it",1,"text"),
 ("🙂","Safe questions","XSTest","It also refuses safe questions",4,"Table 1"),
 ("🎨","Other topics","coding|writing|tutoring|100 rule types","Only the prompted robot follows",3,"text"),
 ("🧮","Still smart?","MMLU|GSM8K|HumanEval|IFEval","Yes, almost no loss beyond SFT",1,"text"),
 ("🧭","No training","guard model|steering","Steering works about as well as prompting",0,"text")])]
# GPU tasks still open, ids and risks from overleaf/official_review/TODOs.md: (icon, knob, chips, question, risk, id)
OPEN=[("🧯","Safe questions in lessons","paired safe questions|3 seeds","Can it learn to stop refusing safe questions?","risk 1","G47"),
 ("⚖️","One more AI judge","Gemma 31B|same answers","Do the judges agree on the size of the switch?","risks 3, 9","G42"),
 ("🔌","Other people's robots","public robots|parts put back","Does the missing-parts mistake happen elsewhere?","risk 4","G48"),
 ("🎨","Eight more rule topics","8 axes|300 questions each","Does the prompted robot still follow?","risk 6","G45"),
 ("🔢","How many paired lessons","1 in 30|1 in 10|1 in 3|3 seeds","How few two-rule lessons are enough?","risk 7","G43"),
 ("📏","Bigger robot, trained","Qwen3 14B|two rules|one rule","Do two rules still beat one at 14B?","risk 8","G44"),
 ("💬","A live user","AI plays the user|10 turns","Does the switch last in a real chat?","risk 10","G46")]
n=sum(len(b[4]) for b in B); h=""
for e,t,c,bg,rows in B:
    h+=f'<div class=blk style="border-color:{c};background:{bg}"><div class=bt style="background:{c}"><span class=be>{e}</span>{t}</div><table>'
    for i,name,ch,res,who,where in rows:
        hot=False
        chips="".join(f'<span class=c style="border-color:{c}">{x}</span>' for x in ch.split("|"))
        w=f'<b>{who}</b> <span class=p>{"👤"*who}</span>' if who else '<span class=own>💡 our idea</span>'
        pl=f'<span class=ok>{where}</span>' if where!="text" else '<span class=no>one line of text</span>' if hot else '<span class=tx>text only</span>'
        h+=f'<tr class="{"hot" if hot else ""}"><td class=i>{i}</td><td class=n>{name}</td><td class=ch>{chips}</td><td class=r>{res}</td><td class=w>{w}</td><td class=pl>{pl}</td></tr>'
    h+="</table></div>"
if OPEN:
    h+='<div class="blk open"><div class=bt style="background:#c62828"><span class=be>⏳</span>Open GPU tasks</div><table>'
    for i,name,ch,res,risk,tid in OPEN:
        chips="".join(f'<span class=c style="border-color:#c62828;border-style:dashed">{x}</span>' for x in ch.split("|"))
        h+=f'<tr><td class=i>{i}</td><td class=n>{name}</td><td class=ch>{chips}</td><td class="r red">{res}</td><td class=w><span class=own>⚠️ {risk}</span></td><td class=pl><span class=no>{tid}: no result</span></td></tr>'
    h+="</table></div>"
css=""".open{border-style:dashed!important;border-color:#c62828!important;background:#fff0f0}.red{color:#b71c1c}*{box-sizing:border-box}body{margin:0;padding:28px 32px;width:1680px;font-family:Arimo,'Noto Color Emoji',sans-serif;color:#111;background:#fff}
h1{font-size:44px;margin:0 0 6px}.sub{font-size:25px;margin:0 0 16px;color:#333}.blk{display:flex;border:4px solid;border-radius:18px;margin:12px 0;overflow:hidden}
.bt{width:150px;color:#fff;font-weight:bold;font-size:25px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;flex:none}.be{font-size:54px}
table{width:100%;border-collapse:collapse;table-layout:fixed}td{padding:7px 8px;font-size:21px;border-bottom:1px solid #0002;vertical-align:middle}tr:last-child td{border-bottom:0}
.i{width:54px;font-size:32px;text-align:center}.n{width:205px;font-weight:bold;font-size:22px}.ch{width:500px}.r{font-weight:bold}.w{width:190px;white-space:nowrap}.p{font-size:17px;letter-spacing:-3px}.own{color:#555;font-size:19px}.pl{width:172px}
.c{display:inline-block;background:#fff;border:2px solid;border-radius:14px;padding:2px 9px;margin:2px;font-size:18px;white-space:nowrap}
.ok,.tx,.no{display:inline-block;border-radius:12px;padding:4px 10px;font-weight:bold;font-size:19px;white-space:nowrap}.ok{background:#1b7f3b;color:#fff}.tx{background:#e5e5e5;color:#333}.no{background:#c62828;color:#fff;font-size:18px}
.hot td{background:#ffe3e3}.hd{display:flex;font-weight:bold;font-size:20px;color:#444;margin-left:154px}.hd div{padding:0 8px}"""
page=f"""<meta charset=utf8><style>{css}</style><h1>🔧 We turned {n} knobs. What happened to the switch?{f' {len(OPEN)} more are open.' if OPEN else ''}</h1>
<p class=sub>A robot gets a rule: strict or relaxed. A <b>switch</b> means it behaves differently when the rule changes.</p>
<div class=hd><div style="width:259px">Knob</div><div style="width:500px">What we tried</div><div style="flex:1">What we saw</div><div style="width:190px">Who asked</div><div style="width:172px">In the 8 pages</div></div>{h}
<p class=sub style="margin:8px 0 0">🟢 <b>Robot size and family</b> were asked most often. Both now have their own panels in Figure 3 of the paper.</p>{"<p class=sub style='margin:4px 0 0'>⏳ <b>Red, dashed</b>: no result yet. The risk number is the one in our list of ten reasons for a rejection.</p>" if OPEN else ""}"""
with tempfile.TemporaryDirectory() as tmp:
    (Path(tmp)/"p.html").write_text(page)
    chrome=next(Path("/root/.cache/ms-playwright").glob("chromium-*/chrome-linux*/chrome"))
    subprocess.run([str(chrome),"--headless","--no-sandbox","--hide-scrollbars",f"--screenshot={HERE/'all_ablations.png'}",f"--window-size=1680,{HEIGHT}",f"file://{tmp}/p.html"],check=True,capture_output=True)
print(f"wrote all_ablations.png: {n} knobs, {len(OPEN)} open GPU tasks")
