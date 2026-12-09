#!/usr/bin/env python3
"""月別・項目別の自動集計デモ

日々の記録が1行ずつ並んだCSVファイル（日付,項目,金額）を読み込んで、
「月 × 項目」の集計表にまとめ直します。

使い方:
    python3 aggregate.py                 # sample_data.csv を集計
    python3 aggregate.py 自分のファイル.csv

出力:
    ・画面に集計表（Markdown形式）を表示
    ・集計結果を summary.csv に保存（Excelやスプレッドシートで開けます）

必要なもの: Python 3（標準ライブラリだけで動きます）
"""

import csv
import sys
from collections import defaultdict
from pathlib import Path


def load_rows(csv_path):
    """CSVを読み、(月, 項目, 金額) のリストにして返す。"""
    rows = []
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            date = (row.get("日付") or "").strip()
            item = (row.get("項目") or "").strip()
            amount = (row.get("金額") or "").strip()
            if not date or not item or not amount:
                continue  # 空行などは読み飛ばす
            month = date[:7]  # 「2026-09-03」→「2026-09」
            rows.append((month, item, int(amount)))
    return rows


def aggregate(rows):
    """月×項目に集計する。項目の並びは最初に登場した順を保つ。"""
    table = defaultdict(lambda: defaultdict(int))
    items = []
    for month, item, amount in rows:
        table[month][item] += amount
        if item not in items:
            items.append(item)
    months = sorted(table)
    return months, items, table


def to_markdown(months, items, table):
    """集計結果をMarkdownの表にする（合計行・合計列つき）。"""
    header = ["月"] + items + ["合計"]
    lines = [
        "| " + " | ".join(header) + " |",
        "|" + "---|" * len(header),
    ]
    grand_total = 0
    item_totals = defaultdict(int)
    for month in months:
        cells = [month]
        row_total = 0
        for item in items:
            value = table[month][item]
            item_totals[item] += value
            row_total += value
            cells.append(f"{value:,}")
        cells.append(f"{row_total:,}")
        grand_total += row_total
        lines.append("| " + " | ".join(cells) + " |")
    total_cells = ["合計"] + [f"{item_totals[i]:,}" for i in items]
    total_cells.append(f"{grand_total:,}")
    lines.append("| " + " | ".join(total_cells) + " |")
    return "\n".join(lines)


def save_summary_csv(months, items, table, out_path):
    """集計結果をCSVでも保存する（Excel等で開ける形式）。"""
    with open(out_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["月"] + items + ["合計"])
        item_totals = defaultdict(int)
        grand_total = 0
        for month in months:
            row_total = sum(table[month][i] for i in items)
            for i in items:
                item_totals[i] += table[month][i]
            grand_total += row_total
            writer.writerow(
                [month] + [table[month][i] for i in items] + [row_total]
            )
        writer.writerow(
            ["合計"] + [item_totals[i] for i in items] + [grand_total]
        )


def main():
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("sample_data.csv")
    if not csv_path.exists():
        print(f"ファイルが見つかりません: {csv_path}")
        sys.exit(1)

    rows = load_rows(csv_path)
    months, items, table = aggregate(rows)

    print(f"読み込んだ明細: {len(rows)}件（{months[0]} 〜 {months[-1]}）\n")
    print(to_markdown(months, items, table))

    out_path = csv_path.with_name("summary.csv")
    save_summary_csv(months, items, table, out_path)
    print(f"\n集計結果を {out_path} に保存しました。")


if __name__ == "__main__":
    main()
