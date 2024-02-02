import argparse
import os
import platform
import sys
import datetime
from pathlib import Path
import numpy as np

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
from utils.augmentations import (Albumentations, augment_hsv, classify_albumentations, classify_transforms, copy_paste,
                                 letterbox, mixup, random_perspective)
from utils.plots import Annotator, colors, save_one_box
from utils.torch_utils import select_device, smart_inference_mode
import time

class YOLO(object):
    @torch.no_grad()
    def __init__(self):
        super(YOLO, self).__init__()
        self.opt = self.parse_opt()
        self.upload_model(self.opt)

    def upload_model(self, opt):
        working_dir = os.path.abspath(os.path.dirname(__file__))
        print(f"work_dir:{working_dir}")
        self.weights = os.path.join(working_dir, "best.pt")  # model path or triton URL
        # self.source = opt.source  # file/dir/URL/glob/screen/0(webcam)
        self.data = opt.data  # dataset.yaml path
        self.imgsz = opt.imgsz  # inference size (height, width)
        self.conf_thres = opt.conf_thres  # confidence threshold
        self.iou_thres = opt.iou_thres  # NMS IOU threshold
        self.max_det = opt.max_det  # maximum detections per image
        self.device = opt.device  # cuda device, i.e. 0 or 0,1,2,3 or cpu
        self.view_img = opt.view_img  # show results
        self.save_txt = opt.save_txt  # save results to *.txt
        self.save_conf = opt.save_conf  # save confidences in --save-txt labels
        self.save_crop = opt.save_crop  # save cropped prediction boxes
        self.nosave = opt.nosave  # do not save images/videos
        self.classes = opt.classes  # filter by class: --class 0, or --class 0 2 3
        self.agnostic_nms = opt.agnostic_nms  # class-agnostic NMS
        self.augment = opt.augment  # augmented inference
        self.visualize = opt.visualize  # visualize features
        self.update = opt.update  # update all models
        self.project = opt.project  # save results to project/name
        self.name = opt.name  # save results to project/name
        self.exist_ok = opt.exist_ok  # existing project/name ok, do not increment
        self.line_thickness = opt.line_thickness  # bounding box thickness (pixels)
        self.hide_labels = opt.hide_labels  # hide labels
        self.hide_conf = opt.hide_conf  # hide confidences
        self.half = opt.half  # use FP16 half-precision inference
        self.dnn = opt.dnn  # use OpenCV DNN for ONNX inference
        self.vid_stride = opt.vid_stride  # video frame-rate stride


        # Directories
         # make dir

        # Load model
        self.device = select_device(self.device)
        self.model = DetectMultiBackend(self.weights, device=self.device, dnn=self.dnn, data=self.data, fp16=self.half)
        self.stride, self.names, self.pt = self.model.stride, self.model.names, self.model.pt
        self.imgsz = check_img_size(self.imgsz, s=self.stride)  # check image size
        # Dataloader
        bs = 1  # batch_size

        self.vid_path, self.vid_writer = [None] * bs, [None] * bs

        # Run inference
        self.model.warmup(imgsz=(1 if self.pt or self.model.triton else bs, 3, *self.imgsz))  # warmup
        self.seen, self.windows, self.dt = 0, [], (Profile(), Profile(), Profile())

    def start_detect(self, image):
        # save_dir = increment_path(Path(self.project) / now_time, exist_ok=self.exist_ok)  # increment run
        # (save_dir / 'labels' if self.save_txt else save_dir).mkdir(parents=True, exist_ok=True)
        # self.save_img = not self.nosave and not source.endswith('.txt')  # save inference images
        # is_file = Path(source).suffix[1:] in (IMG_FORMATS + VID_FORMATS)
        # print("当前图片加载路径为{}".format(source))
        # dataset = LoadImages(source, img_size=self.imgsz, stride=self.stride, auto=self.pt, vid_stride=self.vid_stride)
        detect_img = image.copy()
        detect_ALLTime = 0
        detection = {}
        # ['缺胶', '变形', '少量缺胶', '严重变形', '少量变形', '边角缺胶']
        detection_error = {"缺胶": [], "变形": [], "少量变形": []}
        im = letterbox(detect_img, self.imgsz, stride=self.stride, auto=self.pt)[0]  # padded resize
        im = im.transpose((2, 0, 1))[::-1]  # HWC to CHW, BGR to RGB
        im = np.ascontiguousarray(im)  # contiguous
        # for path, im, im0s, vid_cap, s in dataset:
        singleImg_startTime = time.time()
        with self.dt[0]:
            im = torch.from_numpy(im).to(self.model.device)
            im = im.half() if self.model.fp16 else im.float()  # uint8 to fp16/32
            im /= 255  # 0 - 255 to 0.0 - 1.0
            if len(im.shape) == 3:
                im = im[None]  # expand for batch dim

        # Inference
        print("开始推理")
        with self.dt[1]:
            pred = self.model(im, augment=self.augment, visualize=False)

        # NMS
        print("开始NMS")
        with self.dt[2]:
            pred = non_max_suppression(pred, self.conf_thres, self.iou_thres, self.classes, self.agnostic_nms, max_det=self.max_det)

        # Second-stage classifier (optional)
        # pred = utils.general.apply_classifier(pred, classifier_model, im, im0s)

        # Process predictions
        for i, det in enumerate(pred):  # per image
            self.seen += 1
            im0 = image.copy()
            # p, im0, frame = path, im0s.copy(), getattr(dataset, 'frame', 0)

            # p = Path(p)  # to Path
            # save_path = str(save_dir / p.name)  # im.jpg
            # txt_path = str(save_dir / 'labels' / p.stem) + (
            #     '' if dataset.mode == 'image' else f'_{frame}')  # im.txt
            # s += '%gx%g ' % im.shape[2:]  # print string
            gn = torch.tensor(im0.shape)[[1, 0, 1, 0]]  # normalization gain whwh
            # imc = im0.copy() if self.save_crop else im0  # for save_crop
            annotator = Annotator(im0, line_width=self.line_thickness, example=str(self.names))
            if len(det):
                detection["result"] = "ng"
                # Rescale boxes from img_size to im0 size
                det[:, :4] = scale_boxes(im.shape[2:], det[:, :4], im0.shape).round()
                # Print results
                for c in det[:, 5].unique():
                    n = (det[:, 5] == c).sum()  # detections per class
                    # s += f"{n} {self.names[int(c)]}{'s' * (n > 1)}, "  # add to string
                for *xyxy, conf, cls in reversed(det):
                      # Add bbox to image
                    pointLoca = [int(xyxy[0]), int(xyxy[1]), int(xyxy[2]), int(xyxy[3])]
                    c = int(cls)  # integer class
                    label = None if self.hide_labels else (
                        self.names[c] if self.hide_conf else f'{self.names[c]} {conf:.2f}')
                    if c == 0:
                        detection_error["缺胶"].append(pointLoca)
                    elif c == 1:
                        detection_error["变形"].append(pointLoca)
                    elif c == 2:
                        detection_error["缺胶"].append(pointLoca)
                    elif c == 3:
                        detection_error["变形"].append(pointLoca)
                    elif c == 4:
                        detection_error["少量变形"].append(pointLoca)

                    annotator.box_label(xyxy, label, color=colors(c, True))
            else: # 无缺陷
                detection["result"] = "ok"

            # Stream results
            detection["defect"] = detection_error
        singleImg_endTime = time.time()
        detect_time = singleImg_endTime - singleImg_startTime
        detect_ALLTime += detect_time
        im0 = annotator.result()
        # now_time = datetime.datetime.now()
        # now_time = now_time.strftime("%Y-%m-%d-%H-%M-%S")
        # cv2.imwrite(r'D:\Detect\server\server8_1\result\{}.PNG'.format(now_time), im0)
        # im0 = cv2.resize(im0,(1000,1000))
        # cv2.imshow("im0", im0)
        # cv2.waitKey(0)
        # cv2.destroyAllWindows()
        print("检测完成")
            # Save results (image with detections)

        # Print time (inference-only)
        # LOGGER.info(f"{s}{'' if len(det) else '(no detections), '}{self.dt[1].dt * 1E3:.1f}ms")

        # Print results
        # t = tuple(x.t / self.seen * 1E3 for x in self.dt)  # speeds per image
        # LOGGER.info(f'Speed: %.1fms pre-process, %.1fms inference, %.1fms NMS per image at shape {(1, 3, *self.imgsz)}' % t)
        return detection, im0

    def parse_opt(self):
        parser = argparse.ArgumentParser()
        parser.add_argument('--weights', nargs='+', type=str, default='', help='model path or triton URL')
        # parser.add_argument('--source', type=str, default='', help='file/dir/URL/glob/screen/0(webcam)')
        parser.add_argument('--data', type=str, default=r'E:\pytorch\env1_DianLuBan\yolov5-6.1\data\kaiwu.yaml', help='(optional) dataset.yaml path')
        parser.add_argument('--imgsz', '--img', '--img-size', nargs='+', type=int, default=[640], help='inference size h,w')
        parser.add_argument('--conf-thres', type=float, default=0.25, help="置信度")
        parser.add_argument('--iou-thres', type=float, default=0.45, help='NMS IoU threshold')
        parser.add_argument('--max-det', type=int, default=1000, help='maximum detections per image')
        parser.add_argument('--device', default='', help='cuda device, i.e. 0 or 0,1,2,3 or cpu')
        parser.add_argument('--view-img', action='store_true', help='show results')
        parser.add_argument('--save-txt', action='store_true', help='save results to *.txt')
        parser.add_argument('--save-conf', action='store_true', help='save confidences in --save-txt labels')
        parser.add_argument('--save-crop', action='store_true', help='save cropped prediction boxes')
        parser.add_argument('--nosave', action='store_true', help='do not save images/videos')
        parser.add_argument('--classes', nargs='+', type=int, help='filter by class: --classes 0, or --classes 0 2 3')
        parser.add_argument('--agnostic-nms', action='store_true', help='class-agnostic NMS')
        parser.add_argument('--augment', action='store_true', help='augmented inference')
        parser.add_argument('--visualize', action='store_true', help='visualize features')
        parser.add_argument('--update', action='store_true', help='update all models')
        parser.add_argument('--project', default=ROOT / 'runs/detect', help='save results to project/name')
        parser.add_argument('--name', default='b8_mX_d0_640', help='save results to project/name')
        parser.add_argument('--exist-ok', action='store_true', help='existing project/name ok, do not increment')
        parser.add_argument('--line-thickness', default=3, type=int, help='bounding box thickness (pixels)')
        parser.add_argument('--hide-labels', default=False, action='store_true', help='hide labels')
        parser.add_argument('--hide-conf', default=False, action='store_true', help='hide confidences')
        parser.add_argument('--half', action='store_true', help='use FP16 half-precision inference')
        parser.add_argument('--dnn', action='store_true', help='use OpenCV DNN for ONNX inference')
        parser.add_argument('--vid-stride', type=int, default=1, help='video frame-rate stride')
        opt = parser.parse_args()
        opt.imgsz *= 2 if len(opt.imgsz) == 1 else 1  # expand
        print_args(vars(opt))
        return opt
