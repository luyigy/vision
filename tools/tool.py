import cv2
import numpy as np
import base64
import os
from PIL import Image

from base64 import b64encode

def Img_toBase64(im0):
    _, enc = cv2.imencode('.PNG', im0[..., ::-1])
    img_bin = Image.fromarray(np.uint8(enc)).tobytes()
    img_base64 = b64encode(img_bin)
    base64_string = img_base64.decode('utf-8')
    return base64_string

def base64_to_Img(base64_str):
    # 传入为RGB格式下的base64，传出为RGB格式的numpy矩阵
    byte_data = base64.b64decode(base64_str)  # 将base64转换为二进制
    encode_image = np.asarray(bytearray(byte_data), dtype="uint8")  # 二进制转换为一维数组
    img_array = cv2.imdecode(encode_image, cv2.IMREAD_COLOR)  # 用cv2解码为三通道矩阵
    img_array = cv2.cvtColor(img_array, cv2.COLOR_BGR2RGB)  # BGR2RGB
    return img_array