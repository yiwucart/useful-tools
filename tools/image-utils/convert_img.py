import img2pdf
import os
from datetime import datetime
from PIL import Image, ImageOps

def combine_images_to_pdf(image_folder):
    # 支持的图片格式
    extensions = (".jpg", ".jpeg", ".png", ".bmp")
    
    # 获取所有图片（按文件名排序）
    all_imgs = []
    for f in sorted(os.listdir(image_folder)):
        if f.lower().endswith(extensions):
            all_imgs.append(os.path.join(image_folder, f))

    if not all_imgs:
        print("❌ 未找到图片！")
        return

    # 准备转PDF的图片流（不写本地文件，彻底解决权限问题）
    img_bytes_list = []

    for img_path in all_imgs:
        try:
            with Image.open(img_path) as img:
                # 修正方向 + 转RGB（解决重复灰度图）
                img = ImageOps.exif_transpose(img)
                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")

                # 直接转二进制，不生成临时文件
                from io import BytesIO
                byte_io = BytesIO()
                img.save(byte_io, format="JPEG", quality=95)
                img_bytes_list.append(byte_io.getvalue())

        except Exception as e:
            print(f"⚠️ 跳过：{img_path}")

    if not img_bytes_list:
        print("❌ 无有效图片")
        return

    # 生成PDF文件名
    date_str = datetime.now().strftime("%Y%m%d")
    count = 1
    while True:
        output = f"{date_str}_{count}.pdf"
        if not os.path.exists(output):
            break
        count += 1

    try:
        # A4 标准页面（兼容所有版本 img2pdf）
        a4_size = (img2pdf.mm_to_pt(210), img2pdf.mm_to_pt(297))
        
        with open(output, "wb") as f:
            f.write(img2pdf.convert(img_bytes_list, pagesize=a4_size))
            
        print(f"✅ 成功生成：{output}（A4 标准）")
        
    except Exception as e:
        print(f"❌ 转换失败：{str(e)}")

if __name__ == "__main__":
    combine_images_to_pdf(".")