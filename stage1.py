import csv,json,math,random,sqlite3,sys
from collections import Counter,defaultdict
from decimal import Decimal
from pathlib import Path
FIELDS='recency history_segment history mens womens zip_code newbie channel segment visit conversion spend'.split()
ARMS=('Mens E-Mail','No E-Mail','Womens E-Mail')
SQL=Path(__file__).with_name('eda.sql').read_text()
def development_indices():
    idx=list(range(64000))
    random.Random(4827).shuffle(idx)
    return set(idx[:38400])
def run(path):
    idx=development_indices()
    db=sqlite3.connect(':memory:')
    db.execute("CREATE TABLE dev(segment TEXT, visit INTEGER, conversion INTEGER, cents INTEGER, recency INTEGER, history REAL, newbie INTEGER)")
    check=defaultdict(Counter)
    with Path(path).open(newline='',encoding='utf-8-sig') as f:
        rd=csv.DictReader(f)
        assert rd.fieldnames==FIELDS
        for i,r in enumerate(rd):
            if i not in idx: continue
            assert set(r)==set(FIELDS) and all(r.values())
            a=r['segment']; v=int(r['visit']); c=int(r['conversion']); raw=Decimal(r['spend'])*100
            assert raw==raw.to_integral_value() and a in ARMS and v in (0,1) and c in (0,1) and raw>=0
            assert (raw>0)==bool(c)
            for key in ('mens','womens','newbie'): assert r[key] in ('0','1')
            assert 1<=int(r['recency'])<=12 and float(r['history'])>=0
            q=int(raw)
            db.execute('INSERT INTO dev VALUES (?,?,?,?,?,?,?)',(a,v,c,q,int(r['recency']),float(r['history']),int(r['newbie'])))
            check[a].update(n=1,visits=v,purchases=c,revenue_cents=q,revenue_sq_cents=q*q)
    assert i+1==64000 and sum(z['n'] for z in check.values())==38400
    cur=db.execute(SQL)
    rows={v[0]:dict(zip([d[0] for d in cur.description][1:],v[1:])) for v in cur}
    for a,z in rows.items(): assert all(z[k]==n for k,n in check[a].items())
    control=rows['No E-Mail']
    def value(z): return z['revenue_cents']/z['n']/100
    def varmean(z): return (z['revenue_sq_cents']-z['revenue_cents']**2/z['n'])/(z['n']-1)/z['n']/10000
    contrasts={}
    for a,z in rows.items():
        if a=='No E-Mail': continue
        d=value(z)-value(control); se=math.sqrt(varmean(z)+varmean(control))
        contrasts[a]={'revenue_delta_usd':d,'revenue_ci95_unadjusted':[d-1.96*se,d+1.96*se],
            'visits_delta_pp':100*(z['visits']/z['n']-control['visits']/control['n']),
            'conversion_delta_pp':100*(z['purchases']/z['n']-control['purchases']/control['n'])}
    return {'rows':rows,'contrasts':contrasts,'allocation_srm_chi2_df2':sum((z['n']-12800)**2/12800 for z in rows.values())}
if __name__=='__main__': print(json.dumps(run(sys.argv[1]),indent=2,sort_keys=True,allow_nan=False))
