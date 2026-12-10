import os
from PIL import Image

def batch_resize_images(target_width=None, target_height=None, keep_ratio=True):
    """
    批量调整当前文件夹中图片的尺寸
    
    参数:
    target_width: 目标宽度 (像素)，如果为None则根据高度等比例计算
    target_height: 目标高度 (像素)，如果为None则根据宽度等比例计算
    keep_ratio: 是否保持宽高比 (默认True)
    """
    # 支持的图片格式
    supported_formats = ('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff')
    
    # 获取当前文件夹路径
    current_dir = os.getcwd()
    print(f"正在处理文件夹: {current_dir}")
    
    # 遍历当前文件夹中的所有文件
    for filename in os.listdir(current_dir):
        # 检查文件是否为支持的图片格式
        if filename.lower().endswith(supported_formats):
            file_path = os.path.join(current_dir, filename)
            
            try:
                # 打开图片
                with Image.open(file_path) as img:
                    # 获取原尺寸
                    original_width, original_height = img.size
                    print(f"\n处理图片: {filename}")
                    print(f"原尺寸: {original_width} x {original_height}")
                    
                    # 计算新尺寸
                    if keep_ratio:
                        if target_width and not target_height:
                            # 只指定宽度，按比例计算高度
                            ratio = target_width / original_width
                            new_height = int(original_height * ratio)
                            new_size = (target_width, new_height)
                        elif target_height and not target_width:
                            # 只指定高度，按比例计算宽度
                            ratio = target_height / original_height
                            new_width = int(original_width * ratio)
                            new_size = (new_width, target_height)
                        elif target_width and target_height:
                            # 同时指定宽高，按比例适配（不拉伸）
                            ratio = min(target_width/original_width, target_height/original_height)
                            new_width = int(original_width * ratio)
                            new_height = int(original_height * ratio)
                            new_size = (new_width, new_height)
                        else:
                            print("错误：必须指定目标宽度或高度！")
                            continue
                    else:
                        # 不保持比例，直接使用指定的宽高
                        if not (target_width and target_height):
                            print("错误：不保持比例时必须同时指定宽度和高度！")
                            continue
                        new_size = (target_width, target_height)
                    
                    print(f"新尺寸: {new_size[0]} x {new_size[1]}")
                    
                    # 调整图片尺寸（使用高质量的重采样算法）
                    resized_img = img.resize(new_size, Image.Resampling.LANCZOS)
                    
                    # 保存调整后的图片（覆盖原文件，也可以修改为保存新文件）
                    # 如果想保留原文件，可以将下面的 filename 改为 f"resized_{filename}"
                    resized_img.save(file_path)
                    print(f"✅ 图片 {filename} 处理完成")
                    
            except Exception as e:
                print(f"❌ 处理图片 {filename} 时出错: {str(e)}")
                continue

if __name__ == "__main__":
    # ====================== 配置参数 ======================
    # 目标宽度（像素），设为None则根据高度计算
    TARGET_WIDTH = 300
    # 目标高度（像素），设为None则根据宽度计算
    TARGET_HEIGHT = None
    # 是否保持宽高比（建议设为True，避免图片拉伸变形）
    KEEP_RATIO = True
    # =====================================================
    
    # 执行批量调整
    batch_resize_images(
        target_width=TARGET_WIDTH,
        target_height=TARGET_HEIGHT,
        keep_ratio=KEEP_RATIO
    )
    
    print("\n🎉 所有图片处理完成！")