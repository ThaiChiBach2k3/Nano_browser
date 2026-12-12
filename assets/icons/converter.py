from PIL import Image, ImageChops, ImageDraw


def convert_png_to_ico(
    input_path: str,
    output_ico: str = "app_icon.ico",
    preview_png: str = "app_icon_preview.png",
    corner_radius_ratio: float = 0.20,
    padding: int = 2,
):
    img = Image.open(input_path).convert("RGBA")
    r, g, b, _ = img.split()

    cyan_mask = ImageChops.darker(ImageChops.subtract(b, r), g)
    cyan_mask = cyan_mask.point(lambda p: 255 if p > 80 else 0)
    bbox = cyan_mask.getbbox()

    if not bbox:
        raise ValueError("Không phát hiện được khung icon trong ảnh.")

    left, top, right, bottom = bbox
    side = max(right - left, bottom - top) + padding * 2
    cx = (left + right) / 2
    cy = (top + bottom) / 2

    crop_box = (
        max(0, int(cx - side / 2)),
        max(0, int(cy - side / 2)),
        min(img.width, int(cx + side / 2)),
        min(img.height, int(cy + side / 2)),
    )
    cropped = img.crop(crop_box)
    min_side = min(cropped.size)
    cropped = cropped.crop((0, 0, min_side, min_side))
    print(f"Kích thước logo sau khi cắt: {cropped.size}")

    # Chuẩn hóa về 256x256 để Pillow luôn giữ lại độ phân giải cao nhất
    cropped = cropped.resize((256, 256), Image.Resampling.LANCZOS)

    # Bo góc nền trong suốt
    scale = 4
    w, h = cropped.size
    mask = Image.new("L", (w * scale, h * scale), 0)
    draw = ImageDraw.Draw(mask)
    radius = int(w * scale * corner_radius_ratio)
    draw.rounded_rectangle(
        (0, 0, w * scale - 1, h * scale - 1),
        radius=radius,
        fill=255,
    )
    mask = mask.resize((w, h), Image.Resampling.LANCZOS)
    cropped.putalpha(mask)

    if preview_png:
        cropped.save(preview_png, format="PNG")

    # Đưa bản 256x256 lên đầu tiên
    icon_sizes = [
        (256, 256),
        (128, 128),
        (64, 64),
        (48, 48),
        (32, 32),
        (24, 24),
        (16, 16),
    ]
    cropped.save(output_ico, format="ICO", sizes=icon_sizes)

    # Xác minh các kích thước thực tế đã lưu trong file .ico
    with Image.open(output_ico) as check:
        print(f"Đã tạo {output_ico} gồm các size:", check.info.get("sizes"))


if __name__ == "__main__":
    convert_png_to_ico("icon.png", "app_icon.ico")