import argparse,csv,json,math,sqlite3
from collections import Counter,defaultdict
from decimal import Decimal
from pathlib import Path
from stage1 import development_indices,FIELDS
ARMS=('No E-Mail','Mens E-Mail','Womens E-Mail')
COST_CENTS=10
MIN_ARM=500
MIN_ADVANTAGE_CENTS=10
COST_GRID=(0,10,50,100)
CHANNELS=('Phone','Web','Multichannel')
SEGMENTS=tuple(f'{c}|{r}' for c in CHANNELS for r in ('recent','older'))
POLICIES=('none','fixed','segmented')
def segment(r):
    assert r['channel'] in CHANNELS
    return f"{r['channel']}|{'recent' if int(r['recency'])<=6 else 'older'}"
def rows(path,dev):
    ids=development_indices()
    n=0
    with open(path,newline='',encoding='utf-8-sig') as f:
        reader=csv.DictReader(f)
        assert reader.fieldnames==FIELDS
        for i,r in enumerate(reader):
            n+=1
            if (i in ids)!=dev: continue
            a=r['segment']; q=Decimal(r['spend'])*100
            v,c=int(r['visit']),int(r['conversion'])
            assert a in ARMS and q==q.to_integral_value() and q>=0 and v in (0,1) and c in (0,1)
            assert (q>0)==bool(c) and c<=v and 1<=int(r['recency'])<=12
            yield segment(r),a,int(q),v,c
    assert n==64000
def choose(path):
    data=defaultdict(Counter); total=defaultdict(Counter)
    for s,a,q,v,c in rows(path,True):
        for cell in (data[s,a],total[a]): cell.update(n=1,cents=q,purchases=c,visits=v)
    assert sum(x['n'] for x in total.values())==38400
    expected=json.loads(Path(__file__).with_name('development.json').read_text())['rows']
    for a,x in total.items():
        assert (x['n'],x['cents'],x['purchases'],x['visits'])==tuple(expected[a][k] for k in ('n','revenue_cents','purchases','visits'))
    def net(d,a):
        return d[a]['cents']/d[a]['n']-COST_CENTS*(a!=ARMS[0])
    fixed=max(ARMS,key=lambda a:net(total,a))
    decisions={}
    for s in SEGMENTS:
        d={a:data[s,a] for a in ARMS}
        eligible=min(x['n'] for x in d.values())>=MIN_ARM
        best=max(ARMS,key=lambda a:net(d,a)) if eligible else fixed
        advantage=(net(d,best)-net(d,fixed)) if eligible else None
        action=best if eligible and advantage>=MIN_ADVANTAGE_CENTS else fixed
        decisions[s]={'action':action,'support_ok':eligible,'candidate_advantage_cents':advantage,'arms':{a:dict(d[a]) for a in ARMS}}
    return {'cost_cents':COST_CENTS,'minimum_arm':MIN_ARM,'override_threshold_cents':MIN_ADVANTAGE_CENTS,'fixed_action':fixed,'development_arm_totals':{a:dict(total[a]) for a in ARMS},'segments':decisions}
def actions(policy,s):
    return ARMS[0],policy['fixed_action'],policy['segments'][s]['action']
def estimate(n,total,sq):
    mean=total/n
    var=max(0,(sq-total*total/n)/(n-1))
    se=math.sqrt(var/n)
    return {'mean_usd':mean/100,'se_usd':se/100,'ci95_usd':[(mean-1.96*se)/100,(mean+1.96*se)/100]}
def evaluate(path,p):
    db=sqlite3.connect(':memory:')
    # SQL tables contain private held-out rows in memory only.
    db.execute('CREATE TABLE holdout (stratum TEXT, arm TEXT, cents INT, visit INT, purchase INT)')
    db.execute('CREATE TABLE decision (stratum TEXT PRIMARY KEY, p0 TEXT, p1 TEXT, p2 TEXT)')
    db.executemany('INSERT INTO decision VALUES (?,?,?,?)',[(s,*actions(p,s)) for s in SEGMENTS])
    counts=defaultdict(Counter); groups=Counter(); arm_counts=Counter()
    contrast_pairs=((1,0),(2,0),(2,1))
    diffs=defaultdict(Counter)
    n=0
    for s,a,q,v,c in rows(path,False):
        n+=1; groups[s,a]+=1; arm_counts[a]+=1
        db.execute('INSERT INTO holdout VALUES (?,?,?,?,?)',(s,a,q,v,c))
        act=actions(p,s)
        rev=[3*q*(a==d) for d in act]
        email=[d!=ARMS[0] for d in act]
        for i,d in enumerate(act):
            m=a==d
            counts[i].update(matches=m,email=email[i],rev=rev[i],visits=3*v*m,purchases=3*c*m)
        for cost in COST_GRID:
            net=[rev[i]-cost*email[i] for i in range(3)]
            for i,j in contrast_pairs:
                delta=net[i]-net[j]
                diffs[cost,i,j].update(total=delta,sq=delta*delta)
    assert n==25600
    # Independent SQL aggregation of raw held-out rows + frozen decisions.
    assert dict(((s,a),z) for s,a,z in db.execute('SELECT stratum, arm, COUNT(*) FROM holdout GROUP BY 1,2'))==groups
    db.execute("""CREATE TEMP VIEW pseudo AS SELECT
        3*cents*(arm=p0) r0, 3*cents*(arm=p1) r1, 3*cents*(arm=p2) r2,
        (p0!='No E-Mail') e0, (p1!='No E-Mail') e1, (p2!='No E-Mail') e2,
        (arm=p0) m0, (arm=p1) m1, (arm=p2) m2, visit,purchase
        FROM holdout JOIN decision USING (stratum)""")
    for i in range(3):
        result=db.execute(f'SELECT COUNT(*), SUM(m{i}), SUM(e{i}), SUM(r{i}), SUM(3*visit*m{i}), SUM(3*purchase*m{i}) FROM pseudo').fetchone()
        assert result==(n,*(counts[i][k] for k in ('matches','email','rev','visits','purchases')))
    for (cost,i,j),d in diffs.items():
        x=f'(r{i}-r{j}-{cost}*(e{i}-e{j}))'
        assert db.execute(f'SELECT SUM({x}), SUM({x}*{x}) FROM pseudo').fetchone()==(d['total'],d['sq'])
    values={}
    for i,name in enumerate(POLICIES):
        c=counts[i]
        values[name]={'match_n':c['matches'],'match_share':c['matches']/n,'email_share':c['email']/n,'revenue_usd':c['rev']/n/100,'net_of_email_cost_usd':(c['rev']-COST_CENTS*c['email'])/n/100,'visit_rate':c['visits']/n,'purchase_rate':c['purchases']/n}
    contrasts={str(cost):{f'{POLICIES[i]}_minus_{POLICIES[j]}':estimate(n,diffs[cost,i,j]['total'],diffs[cost,i,j]['sq']) for i,j in contrast_pairs} for cost in COST_GRID}
    primary=contrasts[str(COST_CENTS)]
    decision='segmented' if primary['segmented_minus_fixed']['ci95_usd'][0]>0 and primary['segmented_minus_none']['ci95_usd'][0]>0 else ('fixed' if primary['fixed_minus_none']['ci95_usd'][0]>0 else 'no clear improvement')
    return {'holdout_n':n,'arm_counts':dict(arm_counts),'allocation_chi2_df2':sum((arm_counts[a]-n/3)**2/(n/3) for a in ARMS),'holdout_support':{s:{a:groups[s,a] for a in ARMS} for s in SEGMENTS},'values_at_10c':values,'contrasts_by_cost_cents':contrasts,'decision':decision,'sql_reconciled':True}
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('mode',choices=('freeze','evaluate'))
    ap.add_argument('source')
    ap.add_argument('--policy',default='policy.json')
    a=ap.parse_args()
    if a.mode=='freeze': result=choose(a.source)
    else:
        p=json.loads(Path(a.policy).read_text())
        assert p==choose(a.source), 'policy does not match frozen development rule'
        result=evaluate(a.source,p)
    print(json.dumps(result,sort_keys=True,indent=2,allow_nan=False))
