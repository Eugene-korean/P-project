#!/usr/bin/env python3
"""Generate report figures from completed D4 benchmark artifacts (no rerun)."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ORDER = ['nolimit','mem2G','mem1G','mem768M','mem512M','mem256M']
LABELS = ['No limit','2 GiB','1 GiB','768 MiB','512 MiB','256 MiB']

def read_vmstat(path):
    rows = [line.split() for line in path.read_text().splitlines()
            if line.split() and line.split()[0].isdigit()]
    return np.mean([float(r[15]) for r in rows[1:]]) if len(rows)>1 else np.nan

def read_iostat(path):
    rows = [line.split() for line in path.read_text().splitlines()]
    return {dev: np.mean([float(r[-1]) for r in rows if r and r[0]==dev][1:])
            for dev in ('sda','sdb')}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=Path('D4'))
    p.add_argument('--out',type=Path,default=Path('plots'))
    args=p.parse_args(); root=args.data; out=args.out; out.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(root/'sweep_summary.csv')
    df=df[(df.stage=='D4') & (df.status=='ok') & (df.model=='qwen') & (df.cache=='cold') & (df.n_tokens==4096)]
    if df.duplicated(['condition','storage']).any(): raise ValueError('Duplicate condition/storage rows; select one experiment first.')
    def series(col, storage='raw'):
        return df[df.storage==storage].set_index('condition')[col].reindex(ORDER).to_numpy(dtype=float, copy=True)
    x=np.arange(len(ORDER)); w=.36
    plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':120})
    def setup(title,ylabel):
        fig,ax=plt.subplots(figsize=(9,4.8)); ax.set_title(title,pad=14); ax.set_ylabel(ylabel); ax.set_xticks(x,LABELS); ax.set_xlabel('Memory limit'); ax.grid(axis='y',alpha=.22); ax.set_axisbelow(True); return fig,ax
    def finish(fig,ax,name):
        if ax.get_legend_handles_labels()[0]: ax.legend(frameon=False)
        fig.tight_layout(); fig.savefig(out/(name+'.png'),dpi=300,bbox_inches='tight'); plt.close(fig)
    def pair(title,ylabel,name,a,b,la='RAW',lb='LZ4',ea=None,eb=None):
        fig,ax=setup(title,ylabel)
        ax.bar(x-w/2,a,w,label=la,yerr=ea,capsize=3); ax.bar(x+w/2,b,w,label=lb,yerr=eb,capsize=3)
        for j in range(len(x)):
            if not np.isfinite(a[j]) or not np.isfinite(b[j]): ax.text(x[j],.02,'Missing data',rotation=90,ha='center',va='bottom',transform=ax.get_xaxis_transform(),fontsize=8)
        finish(fig,ax,name)
    raw=series('resume_total_ms_mean'); lz4=series('resume_total_ms_mean','lz4')
    pair('KV cache resume latency','Latency (ms)','01_memory_performance',raw,lz4,ea=series('resume_total_ms_std'),eb=series('resume_total_ms_std','lz4'))
    save_raw=series('save_total_ms_mean'); save_lz4=np.full(len(x),np.nan)
    wait=np.full(len(x),np.nan); sda=wait.copy(); sdb=wait.copy()
    for j,c in enumerate(ORDER):
        path=root/c/'results.csv'
        if path.exists():
            d=pd.read_csv(path); d=d[(d.model=='qwen') & (d.n_tokens==4096) & (d.cache=='cold')]; a=d[d.storage=='raw']; b=d[d.storage=='lz4']
            if len(a) and len(b):
                if not np.isclose(a.resume_total_ms.mean(),raw[j],atol=.002) or not np.isclose(b.resume_total_ms.mean(),lz4[j],atol=.002): raise ValueError(f'{c}: raw results do not match summary')
                save_raw[j]=(a.save_ms+a.fsync_ms).mean(); save_lz4[j]=(b.save_ms+b.fsync_ms+b.compress_ms).mean()
        for name in ('vmstat.log','iostat.log'):
            f=root/c/name
            if not f.exists(): continue
            if name=='vmstat.log': wait[j]=read_vmstat(f)
            else:
                io=read_iostat(f); sda[j]=io['sda']; sdb[j]=io['sdb']
    pair('KV cache save cost','Latency (ms)','02_storage_cost',save_raw,save_lz4)
    restore=series('restore_ms_mean'); prompt=raw-restore
    fig,ax=setup('RAW resume latency breakdown','Latency (ms)'); ax.bar(x,restore,label='Restore'); ax.bar(x,prompt,bottom=restore,label='Resume prompt'); finish(fig,ax,'03_restore_breakdown')
    fig,ax=setup('CPU I/O wait during benchmark','Mean I/O wait (%)'); ax.bar(x,wait,label='CPU I/O wait'); ax.set_ylim(0,100)
    for j in np.where(~np.isfinite(wait))[0]: ax.text(j,3,'Missing',ha='center',fontsize=9)
    finish(fig,ax,'04_cpu_iowait')
    pair('Storage utilization during benchmark','Mean utilization (%)','05_disk_utilization',sda,sdb,'sda','sdb')
    pd.DataFrame({'condition':ORDER,'raw_resume_ms':raw,'lz4_resume_ms':lz4,'recompute_ms':series('recompute_ms_mean'),'raw_save_ms':save_raw,'lz4_save_ms':save_lz4,'raw_restore_ms':restore,'raw_resume_prompt_ms':prompt,'cpu_iowait_pct':wait,'sda_util_pct':sda,'sdb_util_pct':sdb,'raw_speedup':series('speedup_mean'),'lz4_speedup':series('speedup_mean','lz4'),'raw_bytes':series('raw_bytes'),'lz4_bytes':series('lz4_bytes','lz4')}).to_csv(out/'plot_data.csv',index=False)
    print(f'Generated five PNG figures and plot_data.csv in {out.resolve()}')
    for j,c in enumerate(ORDER):
        if any(not np.isfinite(a[j]) for a in (save_lz4,wait,sda,sdb)): print(f'Note: missing detailed data for {c}; no values invented.')

if __name__=='__main__': main()
