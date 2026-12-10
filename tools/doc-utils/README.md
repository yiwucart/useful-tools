# doc-utils — 文档合并

| 脚本 | 用途 |
|---|---|
| `Merge_documents_chinese.py` | 扫描源文件夹，按类型分别合并 Word(.docx) / Excel(.xlsx) / PDF，输出到同名合并文件 |
| `excel_csv.py` | 把当前目录所有 .xlsx 合并成一个 CSV（自动跳过 `~$` 临时文件） |

依赖：`pip install pandas python-docx PyPDF2 openpyxl`

用法：修改脚本内 `source_folder` 为你的目录，直接 `python 脚本名.py`。
注意：合并 PDF 用 PyPDF2，合并 Excel 需要 openpyxl 引擎。
