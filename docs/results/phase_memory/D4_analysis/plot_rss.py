
import json
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent
ROOT = BASE / "D4"

conditions = {
    "nolimit": "No limit",
    "mem2G": "2 GiB",
    "mem1G": "1 GiB",
    "mem768M": "768 MiB",
    "mem512M": "512 MiB",
    "mem256M": "256 MiB"
}

rows = []

# 1. 각 meta.json에서 메모리 데이터 추출
for folder, label in conditions.items():
    path = ROOT / folder / "meta.json"

    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    mem = data["warm_idle_mem"]["qwen"]

    rows.append({
        "Memory Limit": label,
        "RssAnon": mem["RssAnon"],
        "RssFile": mem["RssFile"],
        "VmRSS": mem["VmRSS"]
    })

# 2. DataFrame 생성 및 CSV 저장
df = pd.DataFrame(rows)

print(df.to_string(index=False))

df.to_csv(
    BASE / "rss_composition.csv",
    index=False
)

# 3. 누적 막대그래프 생성
fig, ax = plt.subplots(figsize=(10, 5))

ax.bar(
    df["Memory Limit"],
    df["RssAnon"],
    width=0.45,
    label="RssAnon"
)

ax.bar(
    df["Memory Limit"],
    df["RssFile"],
    bottom=df["RssAnon"],
    width=0.45,
    label="RssFile"
)

# 4. 메모리 수치 표시
for i, row in df.iterrows():
    anon = row["RssAnon"]
    file = row["RssFile"]

    # RssAnon 수치 (하단 막대 중앙)
    ax.text(
        i, anon / 2,
        f"{anon:.1f}",
        ha="center", va="center",
        fontsize=10, color="white"
    )

    # RssFile 수치 (상단 막대 중앙)
    ax.text(
        i, anon + file / 2,
        f"{file:.1f}",
        ha="center", va="center",
        fontsize=10, color="white"
    )

    # 전체 RSS 수치 (막대 상단)
    ax.text(
        i, anon + file + 8,
        f'{row["VmRSS"]:.1f}',
        ha="center", fontsize=10
    )

ax.set_title("Memory Composition under Memory Constraints")
ax.set_xlabel("Memory Limit")
ax.set_ylabel("Resident Memory (MiB)")
ax.set_ylim(0, 750)

ax.legend()
ax.grid(axis="y", alpha=0.25)
ax.set_axisbelow(True)

plt.tight_layout()

plt.savefig(
    BASE / "rss_composition.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
