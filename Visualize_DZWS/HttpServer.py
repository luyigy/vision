import os

from flask import Flask, redirect, render_template, request, make_response,url_for
#from flask_limiter import Limiter
import base64
from YMSchoolSHOW.DetectData import *

# os.environ["http_proxy"] = "http://127.0.0.1:10809"
# os.environ["https_proxy"] = "https://127.0.0.1:10809"

app = Flask(__name__)
rd = os.urandom(66)
app.secret_key = base64.b64encode(rd)
app.debug = True

Data = MyData()
Data = toJson(Data)

#mainImage      目标对象主体图片
#defectImage    缺陷图片列表
#data           整体数据
#index          图片序号
#status         服务状态 （wait:等待自动化系统指令 detection:检测中 complete:检测完成）
inquiryInfo={'mainImage':'','defectImage':[],'data':Data,'index':0,'status':'wait'}

print(inquiryInfo)

@app.route("/", methods=("GET", "POST"))
def index():
    resp = ''

    return make_response(resp, 200) # 对resp进行封装并转换为浏览器可阅读对象？

#用于qt客户端定时轮询当前状态
@app.route("/inquiry", methods=("GET", "POST"))
def inquiry():
    global inquiryInfo
    return make_response(inquiryInfo, 200)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)

