from PIL import Image

img = Image.open("Assets/icon.jpg").convert("RGBA")

img.save(
    "Assets/icon.ico",
    format="ICO",
    sizes=[
        (16, 16),
        (32, 32),
        (48, 48),
        (64, 64),
        (128, 128),
        (256, 256)
    ]
)

print("Icon converted successfully!")