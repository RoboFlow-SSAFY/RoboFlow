from torchvision import transforms
from PIL import Image

class SquarePad:
    def __call__(self, img: Image.Image):
        w, h = img.size
        if w == h: return img
        d = abs(h - w)
        if w < h:  pad = [d // 2, 0, d - d // 2, 0]
        else:      pad = [0, d // 2, 0, d - d // 2]
        return transforms.functional.pad(img, pad, fill=0)

def build_tf_center(img_size: int):
    return transforms.Compose([
        transforms.Resize(int(img_size*1.15)),
        transforms.CenterCrop(img_size),
        transforms.ToTensor(),
        transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225]),
    ])

def build_tf_square(img_size: int):
    return transforms.Compose([
        SquarePad(),
        transforms.Resize(img_size),
        transforms.ToTensor(),
        transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225]),
    ])
