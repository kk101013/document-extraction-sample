# 帳票テキストからの請求情報抽出（サンプル）

請求書やメール本文などのテキストから、請求番号・日付・取引先・金額・支払期限を抽出してCSV/Excelに一覧化するサンプルです。

PDFそのもののOCRではなく、テキスト化済みの帳票を対象にしています。実案件では、PDFの形式やOCR可否を確認してから対応範囲を決めます。

## できること

- 複数のテキスト帳票を一括処理
- 請求番号、請求日、取引先、請求金額、支払期限を抽出
- 日本語表記と英語表記の両方に対応
- 日付を `YYYY-MM-DD` に統一
- 金額を数値化
- 抽出できなかった項目を `要確認` としてレポート
- CSVとExcelに出力

## 実行結果

```
帳票抽出レポート
====================================
- 入力ファイル数 : 4 件
- 抽出OK         : 3 件
- 要確認         : 1 件
- 出力CSV        : invoice_summary.csv
- 出力Excel      : invoice_summary.xlsx
```

## ファイル構成

```
document-extraction-sample/
├─ raw/invoices/
│  ├─ invoice_001.txt
│  ├─ invoice_002.txt
│  ├─ invoice_003.txt
│  └─ invoice_004.txt
├─ extract_invoices.py
├─ output/
│  ├─ invoice_summary.csv
│  ├─ invoice_summary.xlsx
│  └─ extraction_report.txt
├─ requirements.txt
└─ README.md
```

## 使い方

```bash
pip install -r requirements.txt
python extract_invoices.py
```

## 技術メモ

- Python / pandas / openpyxl
- 正規表現による項目抽出
- `pd.to_datetime` による日付正規化
- 金額文字列の数値化
- 抽出できない項目の検出

---
*帳票レイアウト、項目名、出力列は案件ごとに調整できます。PDFや画像の場合は、事前にサンプルファイルで抽出可否を確認します。*
