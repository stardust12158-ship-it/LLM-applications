import sys
from pathlib import Path

import pandas as pd


def main():
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")

    folder = Path(__file__).resolve().parent
    filename = "cleaned_300251_comments.csv"
    csv_path = folder / filename
    if not csv_path.is_file():
        csv_path = folder / "case-nlp" / "case-nlp" / filename

    comments = pd.read_csv(csv_path, usecols=["date", "comment"])
    years = pd.to_datetime(comments["date"], errors="coerce").dt.year
    print(f"共读取 {len(comments):,} 条评论")

    for keyword in ("韭菜", "利好", "崩盘", "涨停"):
        matches = comments["comment"].str.contains(keyword, regex=False, na=False)
        yearly_counts = years[matches].dropna().astype(int).value_counts().sort_index()
        total = matches.sum()

        if yearly_counts.empty:
            print(f"{keyword}：{total:,} 条，暂无可统计的年份")
            continue

        peak_count = yearly_counts.max()
        peak_years = "、".join(str(year) for year in yearly_counts[yearly_counts == peak_count].index)
        print(f"{keyword}：{total:,} 条，最集中年份 {peak_years}（每年 {peak_count:,} 条）")


if __name__ == "__main__":
    main()
