import argparse
import os
import platform
import sys
from pathlib import Path

import torch

FILE = Path(__file__).resolve()
ROOT = FILE.parents[0]  # YOLOv5 root directory
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))  # add ROOT to PATH
ROOT = Path(os.path.relpath(ROOT, Path.cwd()))  # relative

from models.common import DetectMultiBackend
from utils.dataloaders import IMG_FORMATS, VID_FORMATS, LoadImages, LoadScreenshots, LoadStreams
from utils.general import (LOGGER, Profile, check_file, check_img_size, check_imshow, check_requirements, colorstr, cv2,
                           increment_path, non_max_suppression, print_args, scale_boxes, strip_optimizer, xyxy2xywh)
from utils.plots import Annotator, colors, save_one_box
from utils.torch_utils import select_device, smart_inference_mode
import logging
import time


class YOLO(object):
    @torch.no_grad()
    def __init__(self):
        super(YOLO, self).__init__()
        self.select_device()
        self.stride = None
        self.model = None
        self.save_img = True
        self.hide_labels = False  # 检测结果是否包含labels
        self.hide_conf = False  # 检测结果是否包含conf
        self.view_img = True  # 是否检视检测图片
        self.imgsz = ()
        self.pt = None
        self.bs = 1
        from server import modeltest_imgroot
        self.save_dir = os.path.join(modeltest_imgroot, 'result')

    # YOLO
    # 初始化模型
    def load_model(self, model_path):
        imgsz = (1080, 1080)
        self.imgsz = imgsz
        # source = "E:\\pytorch\\env1_DianLuBan\\VOCdevkit\\images\\8_23_test\\01_mouse_bite_10.jpg" # 测试用
        working_dir = os.getcwd()
        device = ""
        weights = os.path.join(working_dir, "yolo", "runs", "best.pt")

        self.device = select_device(device)
        model = DetectMultiBackend(model_path, device=self.device, dnn=False, data=None)
        print("当前加载的模型文件为{}".format(model_path))
        self.model = model
        self.stride, self.names, self.pt, jit, onnx, engine = self.model.stride, self.model.names, self.model.pt, self.model.jit, self.model.onnx, self.model.engine
        self.imgsz = check_img_size(imgsz, s=self.stride)

        # half
        half = False
        half &= (
                        self.pt or jit or onnx or engine) and self.device.type != 'cpu'  # FP16 supported on limited backends with CUDA
        if self.pt or jit:
            model.model.half() if half else model.model.float()
        self.half = half


        print("model has loaded")

    def select_device(self):
        self.device = "GPU"  # 之后要改成device选择框的文本信息


    # 模型初始化
    # def param_show(self):
    @torch.no_grad()
    def yolo(self, img):
        print("开始检测")
        result = {}
        # img = cv2.imread('C:\\Users\\TJZ\Desktop\\QT\\test\\01_short_01.jpg')
        conf_thres = 0.25
        iou_thres = 0.45
        line_thickness = 2
        img0 = img
        # dataset = LoadImages(img, img_size=self.imgsz, stride=self.stride, auto=self.pt)

        bs = 1  # batch_size
        self.model.warmup(imgsz=(1 if self.pt or self.model.triton else bs, 3, *self.imgsz))
        # Run inference 前向推理
        seen, windows, dt = 0, [], (Profile(), Profile(), Profile())
        detect_ALLTime = 0

        with dt[0]:
            im = torch.from_numpy(img0).to(self.model.device)
            im = im.half() if self.model.fp16 else im.float()  # uint8 to fp16/32
            im /= 255  # 0 - 255 to 0.0 - 1.0
            if len(im.shape) == 3:
                im = im[None]  # expand for batch dim

        # Inference
        with dt[1]:
            pred = self.model(im, augment=False, visualize=False)

        # NMS
        print("NMS开始")
        with dt[2]:
            pred = non_max_suppression(pred, conf_thres, iou_thres, classes=False, agnostic_nms=False, max_det=1000)

        # Second-stage classifier (optional)
        # pred = utils.general.apply_classifier(pred, classifier_model, im, im0s)

        # Process predictions
        print("NMS结束")
        for i, det in enumerate(pred):  # per image
            seen += 1
            im0 = img.copy()  # to Path
            gn = torch.tensor(im0.shape)[[1, 0, 1, 0]]  # normalization gain whwh
            annotator = Annotator(im0, line_width=line_thickness, example=str(self.names))
            if len(det):
                # Rescale boxes from img_size to im0 size
                det[:, :4] = scale_boxes(im.shape[2:], det[:, :4], im0.shape).round()

                # Print resultsadd to string

                # Write results
                detectio_error = {"missing": [], "size_error": [], "unnecessary": [], "imprecision":[]}
                detection_ture = {"Ture_circle": []}
                for *xyxy, conf, cls in reversed(det):
                    if self.save_img:  # Add bbox to image
                        pointLoca = [int(xyxy[0]), int(xyxy[1]), int(xyxy[2]), int(xyxy[3])]
                        c = int(cls)  # integer class
                        label = None if self.hide_labels else (self.names[c] if self.hide_conf else f'{self.names[c]} {conf:.2f}')
                        if c == 1:
                            detectio_error["missing"].append(pointLoca)
                        elif c == 2:
                            detectio_error["size_error"].append(pointLoca)
                        elif c == 3:
                            detection_ture["Ture_circle"].append(pointLoca)
                        elif c == 4:
                            detectio_error["unnecessary"].append(pointLoca)
                        annotator.box_label(xyxy, label, color=colors(c, True))

        im0 = annotator.result()
        print("图片检测完成")

        # if type(im0) == np.ndarray:
        #     _, enc = cv2.imencode('.jpg', im0[..., ::-1])
        #     img_bin = Image.fromarray(np.uint8(enc)).tobytes()
        # img_base64 = b64encode(img_bin)
        # base64_string = img_base64.decode('utf-8')

        result["classify"] = "ClassA"
        # result["tag_image"] = im0
        # result["tag_image"] = base64_string
        # if self.view_img:
        #     self.P_img_show(im0)
        # print(timeyolo)
        # return result, detectio_error, detection_ture
        return im0

if __name__ == '__main__':
    eatboy = YOLO()
    # x = eatboy.yolo