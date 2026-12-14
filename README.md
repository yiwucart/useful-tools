# useful-tools

一组通用小工具：图片处理、文档合并。

来源：个人自动化脚本库，挑选通用部分整理。**已移除所有 API 密钥、个人路径和网络证书绕过**。

## 目录

| 工具 | 用途 | 主要依赖 |
|---|---|---|
| [`tools/image-utils/`](tools/image-utils/) | 图片批量改尺寸、图片转 PDF、九宫格拼图 | Pillow, img2pdf |
| [`tools/doc-utils/`](tools/doc-utils/) | Word/PDF 按类型合并、Excel 转 CSV 并合并 | pandas, python-docx, PyPDF2, openpyxl |

## 快速开始

```bash
pip install Pillow img2pdf pandas python-docx PyPDF2 openpyxl
```

各工具详细用法见各自目录的 README.md。

## 安全说明

- 本仓库不含任何真实 API key、token 或个人绝对路径。
- 运行脚本只读写当前目录，不联网上传数据。

## License

未指定。使用风险自负。
