import pandas as pd
import glob
import os
from datetime import datetime  # 导入日期模块

def combine_all_excels():
    # 自动过滤掉类似 ~$ 这种临时文件
    excel_files = [f for f in glob.glob("*.xlsx") if not f.startswith("~$")]
    
    if not excel_files:
        print("文件夹里没找到有效的 Excel 文件。")
        return

    combined_list = []

    for file in excel_files:
        print(f"正在处理: {file}")
        try:
            # 采用你之前运行成功的读取逻辑
            all_sheets = pd.read_excel(file, sheet_name=None) 
            
            for name, df in all_sheets.items():
                if not df.empty:
                    df.insert(0, '品牌/类别', name)
                    df.insert(1, '来源文件', file)
                    combined_list.append(df)
                    print(f"  √ 已提取标签页: {name}")
        except Exception as e:
            print(f"  × 处理 {file} 失败: {e}")

    if combined_list:
        print("\n正在合并数据...")
        final_df = pd.concat(combined_list, ignore_index=True)
        
        # --- 修改部分：生成带日期的文件名 ---
        today_str = datetime.now().strftime("%Y%m%d")  # 获取当前日期，例如 20260412
        output_name = f"{today_str}_NotebookLM_专用合并表.csv"
        # -----------------------------------
        
        final_df.to_csv(output_name, index=False, encoding='utf-8-sig')
        print(f"--- 处理完成！已生成文件: {output_name} ---")

if __name__ == "__main__":
    combine_all_excels()