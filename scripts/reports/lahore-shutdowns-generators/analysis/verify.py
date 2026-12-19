"""Read-only arithmetic and file checks. Python 3.11+, standard library only."""
import csv, hashlib, json, math, re
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from decimal import Decimal as D
from urllib.parse import unquote

base=Path(__file__).resolve().parent
def load(f): return json.loads((base/f).read_text())
def tab(f):
    with (base/f).open(newline='') as src: return list(csv.DictReader(src))
def sha(f): return hashlib.sha256((base/f).read_bytes()).hexdigest()
if not __debug__: raise ValueError("Run without the optimization flag")
for line in (base/'SHA256SUMS.txt').read_text().splitlines():
    h,f=line.split('  ',1)
    assert sha(f)==h,f
e={x['id']:x['value'] for x in load('data.json')['evidence']}
sources={unquote(d['url'].split('/')[-1]):d['sha256'] for d in e['lesco_source_files']}
assert len(sources)==31
for h,f in (s.split('  ',1) for s in (base/'lesco-files.sha256').read_text().splitlines()):
    assert sources.pop(f)==sha('LESCO/'+f)==h
assert not sources
rows=tab('lesco-rows.csv')
days={r['date'] for r in rows}
calendar={(date(2026,10,26)+timedelta(days=i)).isoformat() for i in range(52)}
assert len(days)==40 and days==set(e['lesco_dates']) and calendar-days==set(e['lesco_missing_dates'])
assert len(rows)==7179 and Counter(r['status'] for r in rows)==e['lesco_status']=={'listed':6989,'cancelled':165,'not availed':2,'group cancellation':23}
keep=[r for r in rows if r['status']=='listed']
assert Counter(r['start']+'-'+r['end'] for r in keep)==e['lesco_windows']
assert sum(r['start']=='0900' and r['end']=='1400' for r in keep)==6517 and round(651700/len(keep),1)==93.2
by_day=defaultdict(set)
feeders=defaultdict(set)
for r in keep:
    line=r['division'],r['cir'],r['code']
    feeders[line].add(r['date'])
    if line[0]=='GULBERG': by_day[r['date']].add(line[1:])
for div in e['lesco_divisions']:
    group=[d for (name,_,_),d in feeders.items() if name==div]
    n=sum(len(d)>1 for d in group)
    assert e['lesco_divisions'][div]==dict(listed=len(group),repeated=n,pct=round(100*n/len(group)),feeder_dates=sum(map(len,group)))
assert {d:len(by_day[d]) for d in days}==e['lesco_summary']['gulberg_distinct_feeders_by_day']
assert len(by_day['2026-11-28'])==5
named=[r for r in keep if r['code'] in ('17513','17522')]
assert named==[{k:v for k,v in r.items() if k!='source'} for r in e['lesco_named_feeders']]
assert [(r['page'],r['sr']) for r in named]==[('7','145'),('7','161'),('2','28'),('5','85'),('6','89')]
assert {k:sum((int(r['end'])-int(r['start']))//100 for r in named if r['code']==k) for k in ['17513','17522']}==e['feeder_hours']=={'17513':12,'17522':10}
print('Verified file digests, 31 schedules, 7,179 rows, exclusions, windows, feeder counts and dates.')
scenarios=tab('scenarios.csv')
assert len(scenarios)==33
for row in scenarios:
    a={k:D(v) for k,v in row.items() if k!='group'}
    hours=a['minutes_per_start']*a['starts_per_set_per_day']*a['active_days']/60
    L=hours*a['litres_per_hour_per_set']*a['sets']
    assert L==a['diesel_litres'] and hours==a['hours_per_set']
    assert a['pkr_per_litre']==319 and a['diesel_cost_pkr']==L*319
    for col,lb in [('NOx_kg','4.41'),('PM10_kg','0.31')]:
        expected=L*D('.85')*19300*D(lb)/1000000
        assert abs(a[col]-expected)<=D('0.00000051')
for group in set(r['group'] for r in scenarios):
    assert [{k:float(v) for k,v in r.items() if k!='group'} for r in scenarios if r['group']==group]==e[group]
assert all(n==int(d)*2000/200 for d,n in e['drums'].items())
assert 50*250*.8*.75/1000==e['generator_rating']['simultaneous_mw']==7.5
assert 50*40*90*319==57420000 and 50*40*90*319//4==14355000
assert 50*29.1*90*319==41773050 and round(50*40.3*90*319)==57850650
assert round(1000/10.1711)==round(e['inventory_check']['hours_per_set'])==98
print('Verified 33 scenarios, power, drums, fuel bills and exhaust factors.')
for d,fn in [('gulberg_iii','ag'),('gulberg_iii_2047','ag-now')]:
    f='Air/'+fn+'.html.txt'
    r=e[d]
    assert sha(f)==r['page_sha256'] and r['excerpt'] in (base/f).read_text()
    assert str(r['pm25_ug_m3']) in r['excerpt'] and r['timestamp_utc'] in r['excerpt']
    assert datetime.fromisoformat(r['timestamp_pkt'])==datetime.fromisoformat(r['timestamp_utc'])
raw=load('Air/gfs-original.json')
assert all(load('gfs-20261216.json')[k]==v for k,v in raw.items())
assert raw['hourly']['wind_speed_10m'][20]==2.21 and raw['hourly']['boundary_layer_height'][20]==45
# Independently integrate in one-second steps using the exact retention fraction per second.
for case in e['circle']['cases']:
    u,L,H=case['wind_m_s'],case['side_m'],case['height_m']
    emitted=case['engines']*40*.00508555*1e9/3600
    assert abs(emitted-case['emissions_ug_s'])<1e-6
    retention=math.exp(-u/L)
    buildup=(1-retention)*emitted/(u*L*H)
    series=[0.]
    for j in range(3600): series.append(series[-1]*retention+(buildup if j<case['minutes']*60 else 0))
    end=series[case['minutes']*60]
    assert abs(end-case['added_ug_m3'])<1e-8 and abs(148.9+end-case['illustrative_total_ug_m3'])<1e-8
    assert abs(100*end/148.9-case['percent_increase'])<1e-8
    if case==e['circle']['cases'][0]:
        avg=(sum(series)-end/2)/3600
        assert abs(avg-e['aqi_model']['first_hour_extra_ug_m3'])<1e-5
table=re.findall(r'<tr[^>]*>(.*?)</tr>',(base/'Air/epa-breakpoints.html.txt').read_text(),re.S|re.I)
bp=[]
for tr in table:
    c=re.findall(r'<td>(.*?)</td>',tr)
    if c[1:4]==['88101','7','24 HOUR'] and int(c[5])<=500:
        bp.append([float(c[7]),float(c[8]),int(c[5]),int(c[6])])
assert bp==e['aqi_model']['breakpoints_pm_low_high_index_low_high'],bp
for row in e['aqi_model']['rows']:
    for label,val in [('start','assumed_constant'),('first_hour','first_hour_mean'),('end','end')]:
        x=math.trunc(row[val+'_ug_m3']*10)/10
        low,high,i,j=next(b for b in bp if b[0]<=x<=b[1])
        assert int(.5+((high-x)*i+(x-low)*j)/(high-low))==row[label+'_index']
    assert abs(row['first_hour_mean_ug_m3']-row['assumed_constant_ug_m3']-avg)<1e-5
    assert abs(row['end_ug_m3']-row['assumed_constant_ug_m3']-e['circle']['cases'][0]['added_ug_m3'])<1e-6
print('Verified both display timestamps, weather inputs, nine air cases and nine index equivalents.')
pairs=tab('paired-days.csv')
assert len(pairs)==23
daily={k:float(v) for k,v in csv.reader((base/'Air/iqair-days.csv').read_text().splitlines()[1:])}
assert {r['date'] for r in pairs}==days & daily.keys()
assert all(len(by_day[r['date']])==int(r['listed']) and daily[r['date']]==float(r['pm25_ug_m3']) for r in pairs)
x,y=[int(r['listed']) for r in pairs],[float(r['pm25_ug_m3']) for r in pairs]
def cov(a,b): return len(a)*sum(i*j for i,j in zip(a,b))-sum(a)*sum(b)
r=cov(x,y)/math.sqrt(cov(x,x)*cov(y,y))
assert abs(r-e['paired_days']['pearson_r'])<1e-12
assert len(tab('hourly.csv'))==16
print('Verified daily joins and Pearson correlation',r)
print('Checks reproduce reported inputs and calculations. They cannot validate local runtimes or attributable pollution.')
mapping=load('osm-gulberg2-box.json')
chosen={}
for p in mapping['elements']:
    t=p['tags']
    name=t.get('name','').strip().lower()
    a,b=t.get('amenity'),t.get('building')
    if {a,t.get('healthcare')} & {'hospital','clinic'}: group='hospitals and clinics'
    elif t.get('shop')=='mall' or (b=='retail' and not t.get('shop')): group='malls and plazas'
    elif b=='hotel' or t.get('tourism') in ['hotel','guest_house']: group='hotels and guest houses'
    elif a=='bank': group='banks'
    elif t.get('office') or b in ['office','commercial']: group='offices and commercial buildings'
    elif a in ['restaurant','cafe','ice_cream','fast_food']: group='restaurants and cafes'
    elif a in ['university','school','college']: group='schools and colleges'
    elif t.get('shop'): group='shops'
    elif b and name: group='other named buildings'
    else: continue
    assert 31.5185<=p['lat']<=31.53 and 74.342<=p['lon']<=74.3575
    chosen.setdefault((name or (p['type'],p['id']),round(p['lat'],3),round(p['lon'],3)),group)
assert len(chosen)==e['map']['features']==229 and Counter(chosen.values())==e['map']['by_kind']
print('Verified map groups from the 250 selected features.')
