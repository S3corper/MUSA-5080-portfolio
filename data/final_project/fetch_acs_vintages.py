"""Build Philadelphia ACS data from official historical Census summary files."""
import csv, io, re, sys, time, urllib.request, zipfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
out=Path(sys.argv[1] if len(sys.argv)>1 else 'work/http/data/final_project')
out.mkdir(parents=True,exist_ok=True)
tmp=Path('work/vintage'); tmp.mkdir(parents=True,exist_ok=True)
base='https://www2.census.gov/programs-surveys/acs/summary_file'
vars={'B01003':{1:'popE'},'B09001':{1:'kidsE'},'B08201':{1:'hhE',2:'hh_nocarE'},'B19013':{1:'incomeE'},'B03002':{1:'race_totalE',3:'whiteE'}}
def dl(url,p):
    if p.exists() and p.stat().st_size>100: return p.read_bytes()
    for i in range(3):
        try:
            with urllib.request.urlopen(url,timeout=40) as r: d=r.read()
            p.write_bytes(d)
            return d
        except Exception:
            if i==2: raise
            time.sleep(i+1)
def process(y):
    ver=f'{y}/sequence-based-SF' if y>=2021 else str(y)
    root=f'{base}/{ver}'
    seqbase=f'{root}/data/5_year_seq_by_state/Pennsylvania/Tracts_Block_Groups_Only'
    look=dl(f'{root}/documentation/user_tools/ACS_5yr_Seq_Table_Number_Lookup.txt',tmp/f'lookup{y}.txt')
    sequences={}
    for rr in csv.DictReader(io.StringIO(look.decode('utf-8-sig',errors='replace'))):
        if rr['Table ID'] in vars and rr['Start Position']:
            sequence=int(rr['Sequence Number'])
            for line,name in vars[rr['Table ID']].items():
                sequences.setdefault(sequence,{})[int(rr['Start Position'])+line-2]=name
    assert sum(map(len,sequences.values()))==7,(y,sequences)
    gf=f'g{y}5pa.csv'
    geo=dl(f'{seqbase}/{gf}',tmp/gf)
    rows={}
    for r in csv.reader(io.StringIO(geo.decode('latin1'))):
        if len(r)>4 and r[2]=='140':
            matches=[x for x in r if re.fullmatch(r'14000US42101\d{6}',x)]
            if matches: rows[r[4]]=matches[0].split('US')[1]
    assert 370<=len(rows)<=450,(y,len(rows))
    def get_seq(item):
        seq,fields=item
        filename=f'{y}5pa{seq:04d}000.zip'
        data=dl(f'{seqbase}/{filename}',tmp/filename)
        z=zipfile.ZipFile(io.BytesIO(data))
        data=z.read(next(n for n in z.namelist() if n.lower().startswith('e')))
        found={}
        for rr in csv.reader(io.StringIO(data.decode('latin1'))):
            if len(rr)>5 and rr[5] in rows:
                found[rows[rr[5]]]={nm:rr[ix] for ix,nm in fields.items()}
        assert found.keys()==set(rows.values()),(y,seq,len(found))
        return found
    with ThreadPoolExecutor(6) as pool:
        merged={k:{} for k in rows.values()}
        for group in pool.map(get_seq,sequences.items()):
            for k,v in group.items(): merged[k].update(v)
    with (out/f'asof_acs_{y}.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=['GEOID']+[v for m in vars.values() for v in m.values()])
        w.writeheader()
        for k,v in sorted(merged.items()):w.writerow({'GEOID':k,**v})
    fn=f'cb_{y}_42_tract_500k.zip'
    dl(f'https://www2.census.gov/geo/tiger/GENZ{y}/shp/{fn}',out/f'asof_tracts_{y}.zip')
    print(y,len(rows),sequences,flush=True)
with ThreadPoolExecutor(7) as pool:
    for result in pool.map(process,range(2015,2022)): pass
