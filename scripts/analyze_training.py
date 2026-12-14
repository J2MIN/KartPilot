#!/usr/bin/env python3
"""Analyze fresh KartSim progress CSVs in chronological stage order."""
import argparse
import csv
import json
import statistics as stats
from pathlib import Path


def analyze(paths, output, decision_ms=32):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if decision_ms <= 0:
        raise ValueError("decision_ms must be positive")
    output.mkdir(parents=True, exist_ok=True)
    summaries, series = [], []
    offset = 0.0
    for path in paths:
        with path.open(newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        if not rows:
            raise ValueError(f"Empty CSV: {path}")
        rounds = [int(r["round"]) for r in rows]
        decisions = [int(r["decisions"]) for r in rows]
        if rounds != list(range(1, len(rows)+1)) or decisions[0] <= 0 or any(b <= a for a,b in zip(decisions, decisions[1:])):
            raise ValueError(f"Expected fresh sequential run: {path}")
        elapsed = float(rows[-1]["hours"])*60
        if elapsed <= 0:
            raise ValueError(f"Nonpositive elapsed time: {path}")
        times = [offset + float(r["hours"])*60 for r in rows]
        evaluations = [r for r in rows if r["race_outcome"].strip()]
        finished = [r for r in evaluations if r["race_outcome"] == "finished"]
        race = [float(r["race_s"]) for r in finished]
        best = min((float(r["best_s"]) for r in rows if r["best_s"].strip()), default=None)
        summaries.append(dict(
            stage=path.stem, rounds=len(rows), decisions=decisions[-1], minutes=elapsed,
            evaluations=len(evaluations), finished=len(finished),
            completion_rate=len(finished)/len(evaluations) if evaluations else None,
            best_s=best, mean_s=stats.mean(race) if race else None,
            median_s=stats.median(race) if race else None,
            sample_sd_s=stats.stdev(race) if len(race)>1 else None,
            recent10_mean_s=stats.mean(race[-10:]) if race else None,
            decisions_per_s=decisions[-1]/(elapsed*60),
            max_logged_kl=max(float(r["kl"]) for r in rows),
            failures=[dict(round=int(r["round"]), outcome=r["race_outcome"]) for r in evaluations if r["race_outcome"]!="finished"]))
        series.append((path.stem,times,rows))
        offset += elapsed
    total = sum(s["decisions"] for s in summaries)
    attempts = sum(s["evaluations"] for s in summaries)
    completed = sum(s["finished"] for s in summaries)
    result = dict(stages=summaries, total=dict(
        rounds=sum(s["rounds"] for s in summaries), decisions=total, minutes=offset,
        evaluations=attempts, finished=completed,
        completion_rate=completed/attempts if attempts else None,
        decisions_per_s=total/(offset*60), simulated_hours=total*decision_ms/3600000))
    (output/"summary.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    for field,title,ylabel in [
        ("best_s","Best recorded evaluation time","Seconds"),
        ("entropy","Policy entropy","Entropy"),
        ("kl","Logged KL divergence","KL"),
        ("value_loss","Value loss","Loss"),
        ("fps","Logged throughput","Logged FPS")]:
        fig,ax=plt.subplots(figsize=(9,4.5),layout="constrained")
        for name,times,rows in series:
            pairs=[(t,float(r[field])) for t,r in zip(times,rows) if r[field].strip()]
            if pairs:
                x,y=zip(*pairs)
                ax.plot(x,y,label=name,linewidth=1.4,drawstyle="steps-post" if field=="best_s" else "default")
            if field=="best_s":
                valid=[(t,float(r["race_s"])) for t,r in zip(times,rows) if r["race_outcome"]=="finished"]
                if valid:
                    x,y=zip(*valid)
                    ax.scatter(x,y,s=12,alpha=.5)
        ax.set(title=title,xlabel="Cumulative training time (min)",ylabel=ylabel)
        ax.grid(alpha=.2)
        ax.legend(fontsize=8)
        if field=="value_loss":
            ax.set_yscale("symlog",linthresh=0.0001)
        fig.savefig(output/("learning_curve.svg" if field=="best_s" else field+".svg"))
        plt.close(fig)
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv",type=Path,nargs="+",help="CSV files in chronological order")
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--decision-ms",type=float,default=32)
    args=parser.parse_args()
    if args.decision_ms<=0:
        parser.error("--decision-ms must be positive")
    print(json.dumps(analyze(args.csv,args.output,args.decision_ms)["total"],indent=2))
