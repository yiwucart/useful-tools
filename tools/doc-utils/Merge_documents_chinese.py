import os
import pandas as pd
from docx import Document
from PyPDF2 import PdfMerger

def batch_combine_by_type(source_folder):
    # 获取绝对路径，方便显示
    abs_path = os.path.abspath(source_folder)
    print(f"🚀 开始扫描目录: {abs_path}")
    print("-" * 50)

    # 1. 处理 Word (.docx)
    word_files = sorted([f for f in os.listdir(source_folder) if f.lower().endswith('.docx') and not f.startswith(('~$', '---'))])
    if word_files:
        print(f"📄 发现 {len(word_files)} 个 Word 文档，准备合并...")
        combined_word = Document()
        for i, file in enumerate(word_files):
            print(f"   [{i+1}/{len(word_files)}] 正在加入: {file}")
            path = os.path.join(source_folder, file)
            try:
                sub_doc = Document(path)
                for para in sub_doc.paragraphs:
                    combined_word.add_paragraph(para.text)
                if i < len(word_files) - 1:
                    combined_word.add_page_break()
            except Exception as e:
                print(f"   ❌ 处理 {file} 失败: {e}")
        
        out_name = '---Word合并总表---.docx'
        out_path = os.path.join(source_folder, out_name)
        combined_word.save(out_path)
        print(f"✅ Word 合并完成！生成文件: {out_name}")
        print(f"📍 完整路径: {out_path}\n")

    # 2. 处理 Excel (.xlsx)
    excel_files = sorted([f for f in os.listdir(source_folder) if f.lower().endswith('.xlsx') and not f.startswith(('~$', '---'))])
    if excel_files:
        print(f"📊 发现 {len(excel_files)} 个 Excel 表格，准备合并...")
        out_name = '---Excel合并总表---.xlsx'
        out_path = os.path.join(source_folder, out_name)
        
        try:
            with pd.ExcelWriter(out_path, engine='openpyxl') as writer:
                for i, file in enumerate(excel_files):
                    print(f"   [{i+1}/{len(excel_files)}] 正在写入表格: {file}")
                    path = os.path.join(source_folder, file)
                    df = pd.read_excel(path)
                    # 清理 Sheet 名称（长度限制31，移除特殊字符）
                    sheet_name = file[:25].replace('[', '').replace(']', '').replace('*', '').replace('?', '')
                    df.to_excel(writer, sheet_name=f"{i+1}_{sheet_name}", index=False)
            print(f"✅ Excel 合并完成！生成文件: {out_name}")
            print(f"📍 完整路径: {out_path}\n")
        except Exception as e:
            print(f"   ❌ Excel 合并过程出错: {e}\n")

    # 3. 处理 PDF (.pdf)
    pdf_files = sorted([f for f in os.listdir(source_folder) if f.lower().endswith('.pdf') and not f.startswith('---')])
    if pdf_files:
        print(f"📕 发现 {len(pdf_files)} 个 PDF 文档，准备合并...")
        merger = PdfMerger()
        for i, file in enumerate(pdf_files):
            print(f"   [{i+1}/{len(pdf_files)}] 正在合并: {file}")
            path = os.path.join(source_folder, file)
            try:
                merger.append(path)
            except Exception as e:
                print(f"   ❌ PDF {file} 损坏或无法读取: {e}")
        
        out_name = '---PDF合并总表---.pdf'
        out_path = os.path.join(source_folder, out_name)
        merger.write(out_path)
        merger.close()
        print(f"✅ PDF 合并完成！生成文件: {out_name}")
        print(f"📍 完整路径: {out_path}\n")

    print("-" * 50)
    print("✨ 所有类别处理完毕！现在你可以将生成的文件上传到 NotebookLM 了。")

if __name__ == "__main__":
    # 获取当前执行命令时的目录
    current_dir = os.path.dirname(os.path.abspath(__file__))
    batch_combine_by_type(current_dir)