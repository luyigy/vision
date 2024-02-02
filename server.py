from flask import Flask, request, redirect, session, make_response, render_template
import base64
import json
import threading
import cv2
import numpy as np
import sys
import logging
import os
from tools.tool import *
from yolov5data.new_yolo_detect import YOLO
from get_photo_test import get_photo
import datetime
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
#2.添加项目的绝对路径，使解释器能找到这个路径
sys.path.append(BASE_DIR)

app = Flask(__name__)  # 一个Flask类的对象
rd = os.urandom(66)
app.secret_key = base64.b64encode(rd)

# locTable = Table(table='location')
# locTable.Connect()

# 相机初始化

# yolo初始化
my_yolo = YOLO()


@app.before_first_request
def configure_logging():
    logging.basicConfig(
            filename='error.log',
            level=logging.DEBUG,  # 设置日志级别为 DEBUG
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

@app.route('/', methods=['GET'])  # 根路由 当前网页有用户信息则跳转应用界面，否则跳转登录界面
def default():
    return redirect('/detect')

# @app.route('/detect_save_file', methods=['GET', 'POST'])  # 根路由 当前网页有用户信息则跳转应用界面，否则跳转登录界面
# def detect_main():
#     # files = request.files.getlist('file')
#     files = request.files.get('image')
#     # 进行检
#     if files:
#
#         image_data = files.read()  # 读取文件数据
#         img_array = np.frombuffer(image_data, np.uint8)  # 将数据转换为 NumPy 数组
#         img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
#         files.save(os.path.join(r'E:\WORK\开物工业\originalImg', files.filename))
#
#         print("图片接收成功")

    # fsize = os.path.getsize(filepath)
    # print("客户端所选文件为:", tool_name)
    # response = make_response(send_file(filepath, as_attachment=True))
    # response.headers["Content-Disposition"] = "attachment; filename={}".format(filename.encode().decode('latin-1'))
    # response.headers["Content-length"] = fsize
    # return response

@app.route('/detect', methods=['GET', 'POST'])  # 根路由 当前网页有用户信息则跳转应用界面，否则跳转登录界面
def detect_main():
    # print(1)
    if_detect = request.json["state"]
    if if_detect == "start":
        # 启动拍照并检测
        img = get_photo()
        now_time = datetime.datetime.now()
        now_time = now_time.strftime("%Y-%m-%d-%H-%M-%S")
        cv2.imwrite(os.path.join(r'D:\Detect\orignial img', f"{now_time}.jpg"), img)
        result, detect_img = my_yolo.start_detect(img)
        # result = {"result":"ok"}
        detect_img = cv2.resize(detect_img, (int(720 * detect_img.shape[1]/detect_img.shape[0]), 720))
        base64_img = Img_toBase64(detect_img)
        return make_response({"img":base64_img, "result":result})

if __name__ == '__main__':

    # from gevent import pywsgi
    print(sys.argv)
    # server = pywsgi.WSGIServer(('0.0.0.0',8080),  app)
    # server.serve_forever()
    app.run(host='0.0.0.0', port=2080, debug=False)