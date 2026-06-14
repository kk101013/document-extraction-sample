# -*- coding: utf-8 -*-
"""
帳票テキストから請求情報を抽出するサンプル。

PDFをテキスト化した後の内容や、メール本文に貼られた請求情報から
請求番号・日付・取引先・金額・支払期限を一覧化する想定です。
"""

import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE = Path(__file__).resolve().parent
RAW_DIR = BASE / "raw" / "invoices"
OUT_DIR = BASE / "output"
OUT_CSV = OUT_DIR / "invoice_summary.csv"
OUT_XLSX = OUT_DIR / "invoice_summary.xlsx"
OUT_REPORT = OUT_DIR / "extraction_report.txt"


def nfkc(text: str) -> str:
    return unicodedata.normalize("NFKC", text)


def parse_date(value: str) -> str:
    value = nfkc(value)
    m = re.search(r"(\d{4})年\s*(\d{1,2})月\s*(\d{1,2})日", value)
    if m:
        y, mo, d = m.groups()
        value = f"{y}-{int(mo):02d}-{int(d):02d}"
    dt = pd.to_datetime(value, errors="coerce")
    if pd.isna(dt):
        return ""
    return dt.strftime("%Y-%m-%d")


def parse_amount(value: str) -> int | None:
    digits = re.sub(r"[^\d]", "", nfkc(value))
    if not digits:
        return None
    return int(digits)


def first_match(patterns: list[str], text: str) -> str:
    for pattern in patterns:
        m = re.search(pattern, text, re.MULTILINE | re.IGNORECASE)
        if m:
            return m.group(1).strip()
    return ""


def extract_one(path: Path) -> dict:
    text = nfkc(path.read_text(encoding="utf-8"))

    invoice_no = first_match([
        r"請求番号[ \t]*[:：][ \t]*(\S+)",
        r"Invoice No[ \t]*[:：][ \t]*(\S+)",
        r"No\.[ \t]*(\S+)",
    ], text)
    issue_date = parse_date(first_match([
        r"請求日[ \t]*[:：][ \t]*([^\n]+)",
        r"発行日[ \t]+([^\n]+)",
        r"Date[ \t]*[:：][ \t]*([^\n]+)",
    ], text))
    client = first_match([
        r"取引先[ \t]*[:：][ \t]*([^\n]+)",
        r"宛先[ \t]+([^\n]+)",
        r"Client[ \t]*[:：][ \t]*([^\n]+)",
    ], text)
    total_amount = parse_amount(first_match([
        r"請求金額[ \t]*[:：][ \t]*([^\n]+)",
        r"合計金額[ \t]+([^\n]+)",
        r"Total[ \t]*[:：][ \t]*([^\n]+)",
    ], text))
    due_date = parse_date(first_match([
        r"支払期限[ \t]*[:：][ \t]*([^\n]+)",
        r"お支払期限[ \t]+([^\n]+)",
        r"Due Date[ \t]*[:：][ \t]*([^\n]+)",
    ], text))

    missing = []
    if not invoice_no:
        missing.append("請求番号")
    if not issue_date:
        missing.append("請求日")
    if not client:
        missing.append("取引先")
    if total_amount is None:
        missing.append("請求金額")
    if not due_date:
        missing.append("支払期限")

    return {
        "file": path.name,
        "invoice_no": invoice_no,
        "issue_date": issue_date,
        "client": client,
        "total_amount": total_amount,
        "due_date": due_date,
        "status": "要確認" if missing else "OK",
        "missing_fields": ", ".join(missing),
    }


def main():
    files = sorted(RAW_DIR.glob("*.txt"))
    if not files:
        raise SystemExit(f"入力テキストが見つかりません: {RAW_DIR}")

    rows = [extract_one(path) for path in files]
    df = pd.DataFrame(rows)

    OUT_DIR.mkdir(exist_ok=True)
    df.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
    df.to_excel(OUT_XLSX, index=False)

    report = f"""帳票抽出レポート
====================================
- 入力ファイル数 : {len(files)} 件
- 抽出OK         : {(df['status'] == 'OK').sum()} 件
- 要確認         : {(df['status'] == '要確認').sum()} 件
- 出力CSV        : {OUT_CSV.name}
- 出力Excel      : {OUT_XLSX.name}
"""
    OUT_REPORT.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
