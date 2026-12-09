import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

ORDER = [
    'nolimit', 'mem2G', 'mem1G',
    'mem768M', 'mem512M', 'mem256M'
]

LABELS = [
    'No limit', '2 GiB', '1 GiB',
    '768 MiB', '512 MiB', '256 MiB'
]

BASE = Path(__file__).resolve().parent
OUT = BASE / 'plots'
OUT.mkdir(exist_ok=True)

df = pd.read_csv(BASE / 'D4/sweep_summary.csv')

df = df[
    (df.stage == 'D4') &
    (df.status == 'ok') &
    (df.model == 'qwen') &
    (df.cache == 'cold') &
    (df.n_tokens == 4096)
]

def series(storage):
    return (
        df[df.storage == storage]
        .set_index('condition')['resume_total_ms_mean']
        .reindex(ORDER)
        .to_numpy(dtype=float)
    )

raw = series('raw')
lz4 = series('lz4')

x = np.arange(len(ORDER))
w = 0.4

fig, ax = plt.subplots(figsize=(10, 5))

# 막대 생성 (오차 막대 제거)
bars1 = ax.bar(x-w/2, raw, width=w, label='RAW')
bars2 = ax.bar(x+w/2, lz4, width=w, label='LZ4')

# 각 막대 상단에 수치 표시
ax.bar_label(bars1, fmt='%.1f', padding=4, fontsize=10)
ax.bar_label(bars2, fmt='%.1f', padding=4, fontsize=10)

ax.set_title('KV Cache Resume Latency')
ax.set_xlabel('Memory Limit')
ax.set_ylabel('Latency (ms)')
ax.set_xticks(x, LABELS)

ax.grid(axis='y', alpha=0.25)
ax.set_axisbelow(True)
ax.margins(y=0.15)
ax.set_ylim(bottom=0)
ax.legend()

plt.tight_layout()

plt.savefig(
    OUT / '01_memory_performance.png',
    dpi=300,
    bbox_inches='tight'
)

plt.show()