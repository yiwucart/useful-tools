import os
import random
from PIL import Image, ImageDraw

def make_collage(
        image_folder,  # 图片目录
        num_images=5,  # 随机拼几张
        output_file='collage_9x16.jpg',
        out_w=1080,
        out_h=1920,
        margin=10,
        bg_color=(255,255,255)
    ):
    # 取所有图片文件
    imgs = [os.path.join(image_folder, f) for f in os.listdir(image_folder)
            if f.lower().endswith(('.jpg','.jpeg','.png','.webp','.bmp'))]
    if len(imgs) < num_images:
        print("图片数量不足")
        return

    select_imgs = random.sample(imgs, num_images)
    collage = Image.new("RGB", (out_w, out_h), bg_color)
    
    # 简单自动布局：支持3/5/8张
    layout = {
        3: [(0,0, out_w, out_h//2),
            (0, out_h//2, out_w//2, out_h),
            (out_w//2, out_h//2, out_w, out_h)],
        5: [(0,0, out_w//2, out_h//2),
            (out_w//2,0, out_w, out_h//2),
            (0, out_h//2, out_w//3, out_h),
            (out_w//3, out_h//2, out_w*2//3, out_h),
            (out_w*2//3, out_h//2, out_w, out_h)],
        8: [(0,0, out_w//2, out_h//3),
            (out_w//2,0, out_w, out_h//3),
            (0,out_h//3, out_w//3, out_h*2//3),
            (out_w//3,out_h//3, out_w*2//3, out_h*2//3),
            (out_w*2//3,out_h//3, out_w, out_h*2//3),
            (0,out_h*2//3, out_w//3, out_h),
            (out_w//3,out_h*2//3, out_w*2//3, out_h),
            (out_w*2//3,out_h*2//3, out_w, out_h)],
    }
    boxes = layout.get(num_images)
    if boxes is None:
        # 超出就均匀网格排列
        cols = int(num_images**0.5)
        rows = (num_images+cols-1)//cols
        cell_w, cell_h = out_w//cols, out_h//rows
        boxes = []
        for i in range(num_images):
            r, c = divmod(i, cols)
            boxes.append((c*cell_w, r*cell_h, (c+1)*cell_w, (r+1)*cell_h))

    # 放置图片
    for idx, (img_path, box) in enumerate(zip(select_imgs, boxes)):
        img = Image.open(img_path)
        # 裁切适应区域比例
        bw, bh = box[2]-box[0]-margin*2, box[3]-box[1]-margin*2
        ir, br = img.width/img.height, bw/bh
        if ir > br:
            # 宽图，裁宽
            new_w = int(img.height * br)
            offset = (img.width - new_w)//2
            img = img.crop((offset, 0, offset+new_w, img.height))
        else:
            # 竖图，裁高
            new_h = int(img.width / br)
            offset = (img.height - new_h)//2
            img = img.crop((0, offset, img.width, offset+new_h))
        img = img.resize((bw, bh), Image.LANCZOS)
        collage.paste(img, (box[0]+margin, box[1]+margin))
    collage.save(output_file)
    print(f"已保存: {output_file}")

if __name__ == "__main__":
    # 使用方法：python make_collage_9x16.py images 5 out.jpg
    import sys
    image_folder = sys.argv[1] if len(sys.argv)>1 else "images"
    num_images = int(sys.argv[2]) if len(sys.argv)>2 else 5
    output_file = sys.argv[3] if len(sys.argv)>3 else "collage_9x16.jpg"
    make_collage(image_folder, num_images, output_file)
