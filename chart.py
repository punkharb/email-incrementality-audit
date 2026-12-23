import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
h=json.loads(Path('holdout.json').read_text())
r=h['contrasts_by_cost_cents']['10']
keys=['fixed_minus_none','segmented_minus_none','segmented_minus_fixed']
labels=['Fixed vs no email','Segmented vs no email','Segmented vs fixed']
fig,ax=plt.subplots(figsize=(9,3.8))
for y,k,label,color in zip([2,1,0],keys,labels,['#157A6E','#527BA2','#BD6A38']):
    x=r[k]['mean_usd']; low,high=r[k]['ci95_usd']
    ax.errorbar(x,y,xerr=[[x-low],[high-x]],fmt='o',capsize=5,color=color,markersize=7,linewidth=2)
    ax.text(high+0.035,y,f'{x:+.3f}',va='center',color=color,fontsize=10)
ax.axvline(0,color='#6F7780',linestyle='--',linewidth=1)
ax.set_yticks([2,1,0],labels)
ax.set_xlim(-0.4,1.35); ax.set_ylim(-0.55,2.55)
ax.set_xlabel('Difference in USD per eligible customer')
ax.set_title('Does targeting improve email campaign value?',loc='left',weight='bold',fontsize=14)
fig.text(0.12,0.02,'Held-out N = 25,600 | assumed $0.10 per email | approximate unadjusted paired 95% intervals',fontsize=9,color='#525A63')
ax.spines[['top','right','left']].set_visible(False); ax.grid(axis='x',alpha=.15)
fig.tight_layout(rect=(0,.07,1,1)); fig.savefig('contrasts.png',dpi=160)
