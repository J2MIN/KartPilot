#!/usr/bin/env python3
"""Reproduce EXP-003 paired physics-engine benchmark from saved CSV and logs."""
import argparse
import csv
import json
import re
import statistics as stats
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def analyze(data, output):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    output.mkdir(parents=True, exist_ok=True)
    runs, rows, reference = {}, {}, None
    for path in sorted(data.glob('*-config.json')):
        prefix = path.name.removesuffix('-config.json')
        cfg = json.loads(path.read_text())
        key = (cfg['seed'], cfg['engine'])
        require(key not in runs, f'Duplicate run: {key}')
        common = {k:v for k,v in cfg.items() if k not in {'name','engine','seed'}}
        if reference is None:
            reference = common
        require(common == reference, f'Unexpected config difference: {prefix}')
        with (data / f'{prefix}-progress.csv').open(newline='') as f:
            r = list(csv.DictReader(f))
        log = (data / f'{prefix}-log.txt').read_text()
        batch = cfg['workers'] * cfg['envs'] * cfg['rollout']
        require(bool(r) and all(int(x['round'])==i and int(x['decisions'])==i*batch for i,x in enumerate(r,1)), f'Invalid rounds: {prefix}')
        require(all(float(x['fps'])>0 for x in r), f'Invalid FPS: {prefix}')
        start = re.search(r'^started from (\S+): (\d+) decisions, best race ([\d.]+) s',log,re.M)
        require(start and start[1]==cfg['init'], f'Initial checkpoint mismatch: {prefix}')
        header = log.splitlines()[1]
        for token in (f'engine={cfg["engine"]}', 'device=mps', f'envs={cfg["workers"]*cfg["envs"]}', f'threads={cfg["torch_threads"]}', f'inferenceThreads={cfg["inference_threads"]}',f'pipeline={cfg["pipeline"]}'):
            require(token in header.split(), f'Execution mismatch {prefix}: {token}')
        end = re.search(r'RESULT stopped after (\d+) decisions, (\d+) rounds, best race ([\d.]+) s',log)
        require(end and int(end[1])==int(r[-1]['decisions']) and int(end[2])==len(r), f'Incomplete log: {prefix}')
        load = json.loads((data/f'{prefix}-load-status.json').read_text())
        request = json.loads((data/f'{prefix}-load-request.json').read_text())
        for item in (load,request):
            require(all(item[k]==cfg[k] for k in ('workers','envs')), f'Load mismatch: {prefix}')
        require(not load['failed'], f'Load failure: {prefix}')
        timings = re.findall(r'^round\s+\d+.*?sim=(\d+)% update=(\d+)%',log,re.M)
        require(len(timings)==len(r), f'Missing timings: {prefix}')
        fps = [float(x['fps']) for x in r]
        evaluations = [x for x in r if x['race_outcome']]
        finished = [float(x['race_s']) for x in evaluations if x['race_outcome']=='finished']
        collisions = [int(v) for v in re.findall(r'^RACE .*?collisions=(\d+)',log,re.M)]
        runs[key] = dict(name=cfg['name'], seed=key[0], engine=key[1], rounds=len(r), decisions=int(end[1]), hours=float(r[-1]['hours']), fps_mean=stats.mean(fps), fps_sd=stats.stdev(fps), fps_min=min(fps), fps_max=max(fps), sim_pct=stats.mean(int(x[0]) for x in timings), update_pct=stats.mean(int(x[1]) for x in timings), evaluations=len(evaluations), finished=len(finished), mean_s=stats.mean(finished) if finished else None, best_s=float(end[3]), collisions=sum(collisions), initial_decisions=int(start[2]), initial_best_s=float(start[3]), load_snapshot_evaluating=load['evaluating'])
        rows[key]=r
    seeds=sorted({k[0] for k in runs})
    require(len(seeds)==3 and set(runs)=={(s,e) for s in seeds for e in ('js','native')}, 'Expected three complete seed pairs')
    pairs=[]
    for s in seeds:
        a,b=rows[s,'js'],rows[s,'native']
        n=min(len(a),len(b))
        require(set(a[0])==set(b[0]), 'CSV schema mismatch')
        cols=sorted(set(a[0])-{'hours','fps'})
        differences=[dict(round=i+1,field=c) for i in range(n) for c in cols if a[i][c]!=b[i][c]]
        pairs.append(dict(seed=s, common_rounds=n, common_decisions=int(a[n-1]['decisions']), compared_cells=n*len(cols), differences=differences, matching_rounds=n-len({d['round'] for d in differences}), common_evaluations=sum(bool(x['race_outcome']) for x in a[:n]), fps_gain_pct=100*(runs[s,'native']['fps_mean']/runs[s,'js']['fps_mean']-1)))
    engines={}
    for e in ('js','native'):
        rr=[runs[s,e] for s in seeds]; f=[x['fps_mean'] for x in rr]
        engines[e]=dict(fps_mean=stats.mean(f), between_run_sd=stats.stdev(f), decisions=sum(x['decisions'] for x in rr), sim_pct=stats.mean(x['sim_pct'] for x in rr), update_pct=stats.mean(x['update_pct'] for x in rr))
    parity=[]; coverage={}
    for p in sorted((data/'parity').glob('*.log')):
        t=p.read_text(); m=re.search(r'IDENTICAL: (\d+) ticks, (\d+) decisions, (\d+) resets',t)
        require(m and 'SUMMARY identical=1 different=0 skipped=0' in t, f'Parity not passed: {p.name}')
        parity.append(dict(test=p.stem,ticks=int(m[1]),decisions=int(m[2]),resets=int(m[3])))
        flags=re.search(r'ticks with flag set: (.*)',t)
        if flags:
            for k,v in re.findall(r'(\w+) (\d+)',flags[1]): coverage[k]=coverage.get(k,0)+int(v)
    require(len(parity)==4,'Expected four parity logs')
    result=dict(runs=list(runs.values()),pairs=pairs,engines=engines, fps_gain_pct=100*(engines['native']['fps_mean']/engines['js']['fps_mean']-1), decisions_gain_pct=100*(engines['native']['decisions']/engines['js']['decisions']-1),parity=parity,coverage=coverage,notes=['FPS is arithmetic mean of round FPS, then equal-weight mean across runs.', 'CSV equality is recorded precision, not model weight equality.', 'Load snapshots do not prove continuous configuration; per-round decision counts also checked.'])
    (output/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    def save(fig,ax,name,title,xlabel,ylabel):
        ax.set(title=title,xlabel=xlabel,ylabel=ylabel); ax.grid(alpha=.2); fig.savefig(output/f'{name}.svg'); plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4.5),layout='constrained')
    for j,e in enumerate(('js','native')): ax.bar([i+(j-.5)*.36 for i in range(len(seeds))],[runs[s,e]['fps_mean'] for s in seeds],width=.36,label=e)
    ax.set_xticks(range(len(seeds)),[str(s) for s in seeds]); ax.legend(); save(fig,ax,'throughput','Mean round throughput by seed','Seed','Decisions/s')
    for field,name,title,ylabel in [('fps','fps','Round throughput','Decisions/s'),('decisions','cumulative_decisions','Cumulative decisions','Decisions'),('race_s','learning_curve','Finished evaluation time','Seconds'),('entropy','entropy','Policy entropy','Entropy'),('kl','kl','Logged KL divergence','KL'),('value_loss','value_loss','Value loss','Loss')]:
        fig,axes=plt.subplots(3,1,figsize=(9,8),layout='constrained')
        for s,ax in zip(seeds,axes):
            for e,style in [('js','-'),('native','--')]:
                rr=rows[s,e]; pts=[(float(x['hours'])*60 if field=='decisions' else int(x['round']),float(x[field])) for x in rr if x[field] and (field!='race_s' or x['race_outcome']=='finished')]; xx,yy=zip(*pts); ax.plot(xx,yy,style,label=e,linewidth=1.1,marker='.' if field=='race_s' else None)
            ax.set(title=f'Seed {s}',xlabel='Logged minutes' if field=='decisions' else 'Round',ylabel=ylabel); ax.grid(alpha=.2); ax.legend()
        fig.suptitle(title); fig.savefig(output/f'{name}.svg'); plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,4),layout='constrained'); bottom=[0,0]
    for field,label in [('sim_pct','Simulation'),('update_pct','PPO update'),('other','Remainder')]:
        vals=[engines[e][field] if field!='other' else 100-engines[e]['sim_pct']-engines[e]['update_pct'] for e in ('js','native')]; ax.bar(['JS','Native'],vals,bottom=bottom,label=label); bottom=[a+b for a,b in zip(bottom,vals)]
    ax.legend(); save(fig,ax,'bottleneck','Mean logged timing shares','Engine','Percent')
    fig,ax=plt.subplots(figsize=(9,7),layout='constrained'); items=sorted(coverage.items(),key=lambda x:x[1]); ax.barh([x[0] for x in items],[x[1] for x in items]); save(fig,ax,'parity_coverage','Parity flag coverage','Active ticks','Flag')
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    result=analyze(args.data,args.output)
    print(json.dumps({k:result[k] for k in ('engines','fps_gain_pct','decisions_gain_pct','pairs','parity')},indent=2))
