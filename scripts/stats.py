# Design by Diva
"""Refresh public-only metrics. Prepare the entire snapshot before replacing files."""
import json
import os
import re
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
ACCOUNT = "adivavav"
COLORS = ["#303D54","#485A79","#7994B3","#9DBFD8","#BDA9D9"]
PALETTE = ["#BDA9D9","#9DBFD8","#F1D5E4","#7994B3","#DBC1A9","#9EC6BC","#DDD4EC"]
def get(url):
    with urlopen(Request(url,headers={"User-Agent":"digital-ocean-public-statistics"}),timeout=25) as response:
        return response.read()
def curated():
    languages=Counter()
    names=[]
    for aliases in json.loads((ROOT/"data/curated.json").read_text()):
        for alias in aliases:
            if not re.fullmatch(r"[A-Za-z0-9_-]+",alias):raise ValueError("Invalid alias")
            api=f"https://api.github.com/repos/{ACCOUNT}/{alias}"
            try:meta=json.loads(get(api))
            except HTTPError as exc:
                if exc.code==404:continue
                raise
            if meta["private"] or meta["full_name"].lower() not in [f"{ACCOUNT}/{n}".lower() for n in aliases]:raise ValueError("Unexpected repository")
            counts=json.loads(get(api+"/languages"))
            if not all(type(v) is int and v>0 for v in counts.values()):raise ValueError("Invalid byte count")
            languages.update(counts);names.append(meta["full_name"]);break
        else:raise ValueError("Curated repository unavailable")
    if not languages:raise ValueError("Missing language data")
    return names,dict(languages.most_common())
class Calendar(HTMLParser):
    def __init__(self):
        super().__init__();self.cells={};self.tips={};self.key=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="td" and "data-date" in a:self.cells[a["id"]]=(a["data-date"],int(a["data-level"]))
        if tag=="tool-tip":self.key=a.get("for")
    def handle_data(self,data):
        if self.key:self.tips[self.key]=self.tips.get(self.key,"")+data
    def handle_endtag(self,tag):
        if tag=="tool-tip":self.key=None
def calendar(today):
    try:start=today.replace(year=today.year-1)+timedelta(days=1)
    except ValueError:start=date(today.year-1,3,1)
    days={}
    for yr in range(start.year,today.year+1):
        parser=Calendar()
        parser.feed(get(f"https://github.com/users/{ACCOUNT}/contributions?from={yr}-01-01&to={yr}-12-31").decode())
        for key,(day,level) in parser.cells.items():
            if start.isoformat()<=day<=today.isoformat():
                m=re.match(r"\s*(No|[\d,]+) contributions? on ",parser.tips.get(key,""))
                if not m or not 0<=level<=4:raise ValueError("Invalid public calendar")
                days[day]=[0 if m[1]=="No" else int(m[1].replace(",","")),level]
    if len(days)!=(today-start).days+1:raise ValueError("Incomplete calendar")
    return dict(sorted(days.items()))
def reef(days,animated):
    first=date.fromisoformat(next(iter(days))); origin=first-timedelta(days=(first.weekday()+1)%7)
    cells=[]
    for day,(_,level) in days.items():
        i=(date.fromisoformat(day)-origin).days
        cells.append(f'<rect x="{12+i//7*10}" y="{17+i%7*10}" width="8" height="8" fill="{COLORS[level]}"/>')
    motion='<animateTransform attributeName="transform" type="translate" values="0 0;20 -2;0 0" dur="10s" repeatCount="indefinite"/>' if animated else ''
    coral='<g fill="none" stroke="#D786B3" stroke-width="2"><path d="M24 111v-14l-5 -5m5 10 6 -6m4 15v-9l4 -5m476 14v-15l-6 -5m6 9 6 -7m7 18v-9l4 -4"/></g>'
    bubbles='<g fill="none" stroke="#9DBFD8"><circle cx="45" cy="95" r="1.5"/><circle cx="499" cy="92" r="2"/></g>'
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 554 111"><!-- Design by Diva --><rect width="554" height="111" fill="#202B40"/>'+''.join(cells)+coral+bubbles+'<g>'+motion+'<path d="M260 98l5 -4h6l4 3 6 -3v8l-6 -3 -5 3h-6z" fill="#9DBFD8"/><path d="M265 95h5v1h-5z" fill="#FFA8D7"/><path d="M263 97h1v1h-1z" fill="#202B40"/></g></svg>'
def refresh(today=None):
    now=datetime.now(timezone.utc)
    names,langs=curated();days=calendar(today or now.date())
    total=sum(langs.values()); count=sum(v[0] for v in days.values());stamp=now.isoformat(timespec="seconds")
    rows=[];rects=[];offset=0
    for i,(name,n) in enumerate(langs.items()):
        share=100*n/total
        rects.append(f'<rect x="{offset:.5f}" width="{share:.5f}" height="3" fill="{PALETTE[i%len(PALETTE)]}"/>')
        offset+=share;rows.append(f"{escape(name)} {share:.2f}%")
    summary=f"**{count:,} publicly visible contributions** · {next(iter(days))} through {next(reversed(days))}\n\n"
    summary+=f"**{len(names)} curated repositories** · "+", ".join(n.split("/")[1] for n in names)+"\n\n"
    summary+="![Curated repository language distribution](assets/languages.svg)\n\n"+" · ".join(rows)+"\n\nLanguage shares measure source bytes across the curated projects.\n\nLast successful update (UTC) · "+stamp
    readme=(ROOT/"README.md").read_text(encoding="utf8");begin="<!-- stats:start -->";end="<!-- stats:end -->"
    if readme.count(begin)!=1 or readme.count(end)!=1:raise ValueError("Missing statistics markers")
    files={"assets/reef.svg":reef(days,True),"assets/reef-static.svg":reef(days,False),
           "assets/languages.svg":'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 3"><!-- Design by Diva -->'+''.join(rects)+'</svg>',
           "data/snapshot.json":json.dumps(dict(updated=stamp,repositories=names,language_bytes=langs,calendar=days),indent=2),
           "README.md":readme.split(begin)[0]+begin+"\n\n"+summary+"\n\n"+end+readme.split(end)[1]}
    with TemporaryDirectory(dir=ROOT) as staging:
        for path,content in files.items():(Path(staging)/Path(path).name).write_text(content,encoding="utf8")
        for path in files:os.replace(Path(staging)/Path(path).name,ROOT/path)
if __name__=="__main__":refresh()

