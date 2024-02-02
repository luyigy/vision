from PyQt6.QtWidgets import *
from PyQt6 import QtGui,QtCore
from PyQt6.QtGui import QImage, QPixmap
import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from Visualize_DZWS.VisualDashboard import Ui_Dialog
import ctypes,win32con
import ctypes.wintypes
import pywintypes
import win32gui
from Visualize_DZWS.BorderlessWindow import BorderlessWindow
import requests
from PyQt6.QtCharts import QChart, QChartView, QPieSeries, QPieSlice
from PyQt6.QtGui import QPainter, QPen
from PyQt6.QtCharts import QValueAxis, QChartView, QLineSeries
from PyQt6.QtCore import Qt, QPointF,QThread,pyqtSignal
from Visualize_DZWS.DetectData import *
import base64
import numpy as np
import time
import datetime
import json

WM_DM_TEMP_VALUE = win32con.WM_APP + 0x3053

class COPYDATASTRUCT(ctypes.Structure):
    _fields_ = [
        ('dwData', ctypes.wintypes.LPARAM),
        ('cbData', ctypes.wintypes.DWORD),
        ('lpData', ctypes.c_void_p)
    ]
PCOPYDATASTRUCT = ctypes.POINTER(COPYDATASTRUCT)

class IMAGEVIEWSTRUCT(ctypes.Structure):
    _fields_ = [
        ('number', ctypes.c_int32),
        ('images', (ctypes.c_char*512)*16)
    ]
PIMAGEVIEWSTRUCT = ctypes.POINTER(IMAGEVIEWSTRUCT)



class ImageView_Dialog(BorderlessWindow, Ui_Dialog):
    updataView = pyqtSignal()
    def __init__(self):
        super().__init__()

        from PyQt6.QtCore import QTimer
        self.ID = 0
        self.starttime = datetime.datetime.now()
        # self.Data = MyData()
        self.timer = QTimer(self)  # 初始化一个定时器
        self.timer.timeout.connect(self.askDetect)  # 计时结束调用operate()方法
        self.updataView.emit()
        self.timer.start(1000)  # 设置计时间隔并启动
        self.url = "http://10.21.8.8:8088/show"
        self.http = requests.Session()
        self.headers = {'content-type': "application/json"}

        self.data = {
            'order': 'finish',
        }

    def askDetect(self):
        try:
            start = time.time()
            import requests
            # http = requests.session()
            resp = self.http.get(self.url)
            Data = resp.json()
            data = Data['data']
            endtime = datetime.datetime.now()
            running_time = float('%.2f' % (float((endtime - self.starttime).seconds) / 3600))
            msg = '连续工作时长：{:.2f}小时\n检测产品数：{}件\n合格产品数：{}件\n不合格产品数：{}件\n' \
                  '放料台是否有料：{}\n剩余PCB板数量：{}件\n合格率：{:.2f}%\n'.format(
                running_time, data['count'], data['ok'], data['error'],"有" if Data["PCB_state"] == 1 else "无",
                Data["rest_num"], data['ok'] / data['count'] if data['count'] != 0 else 0)
            self.plainTextEdit.setPlainText(msg)
            if Data['status'] == 'done':
                self.DetectImage(Data)
            # else:
                # self.label.setText('注塑零件检测状态展示板-等待新任务')
            end = time.time()
            print("读取数据时间：{}".format(end - start))
        except Exception as e:
            print(e)
        #处理返回数据
        # Data = fromJson(resp)
        # return Data

        # Data = fromJson(resp) # 获取网页更新的信息，resp = inquiryInfo={'mainImage':'','defectImage':[],'data':Data,'index':0,'status':'wait'}
        # 即需要在网页上传inquiryInfo格式的信息

        # print(Data)

    def showImage(self,index):
        if(index>len(self.images)):
            return
        else:
            print('show Image')
            frame = QImage(self.images[index])
            pix = QPixmap.fromImage(frame)
            item = QGraphicsPixmapItem(pix)
            scene = QGraphicsScene()
            scene.addItem(item)
            self.graphicsView.setScene(scene)

    def nativeEvent(self, eventType, message): # 固定的写法
        import locale
        mess = ctypes.wintypes.MSG.from_address(message.__int__())
        if mess.message == win32con.WM_COPYDATA:
            pCDS = ctypes.cast(mess.lParam, PCOPYDATASTRUCT)
            s = ctypes.cast(pCDS.contents.lpData,PIMAGEVIEWSTRUCT).contents
            index = 0
            _,defaultlocale = locale.getdefaultlocale()
            self.images =[]
            for image in s.images:
                if(index>=s.number):
                    break
                self.images.append(image.value.decode(defaultlocale))
                index+=1
            print(f"收到来自句柄{mess.wParam}的消息:{self.images}")

            #self.Dialog.setParent(mess.wParam); #指定父窗口
            #self.Dialog.setWindowFlags(QtCore.Qt.FramelessWindowHint)
            #self.Dialog.show()

            self.showImage(0)
        elif mess.message == WM_DM_TEMP_VALUE:
            if(mess.lParam==1):
                self.Dialog.maxShow()
            elif(mess.lParam==0):
                self.Dialog.minShow()
            else:
                geometry = self.Dialog.geometry()
                if(geometry.width()<10 and geometry.height()<10):
                    self.Dialog.maxShow()
                else:
                    self.Dialog.minShow()
        elif mess.message == win32con.WM_DESTROY:
            print('退出')
            self.Dialog.closeEvent(None)

        return False, 0


    def setupUi(self,Dialog):
        super().setupUi(Dialog)

        icon = QtGui.QIcon()
        icon.addPixmap(QtGui.QPixmap("./datas/favicon.ico"), QtGui.QIcon.Mode.Normal, QtGui.QIcon.State.Off)
        self.Dialog = Dialog
        Dialog.setWindowIcon(icon)
        Dialog.bindView(self)

        self.updataView.connect(self.DetectImage)

    def drawCurve(self,window,yList):
        print(window)

        from PyQt6.QtGui import QPainter, QBrush
        # 创建一个存放曲线的容器，其实可以不用指定父类QWidget，后续进行show();但是由于我们实际是不可能的一个窗口就放一个曲线，所以建议指定父类
        charView = QChartView(window)
        charView.setGeometry(0, 0, 320, 320)
        # charView.setRenderHint(QPainter.Antialiasing)  # 抗锯齿, 可以使曲线放大缩小的时候不会失真

        # 2、坐标轴
        # x轴
        x_Aix = QValueAxis()  # 定义x轴，实例化x轴
        x_Aix.setRange(1, 12.0)  # 设置量程
        x_Aix.setLabelFormat("%0.0f")  # 设置坐标轴坐标显示精确到小数点后0位
        x_Aix.setTickCount(12)  # 设置x轴划分
        x_Aix.setMinorTickCount(1)  # 设置每个单元格划分后，有几个小的分级
        x_Aix.setTitleText('月份(月)')  # 轴标题设置
        x_Aix.setLabelsAngle(30)  # 设置标签的角度，单位为度

        # y轴
        y_Aix = QValueAxis()  # 定义y轴
        y_Aix.setRange(0.00, 100.0)
        y_Aix.setLabelFormat("%0.1f")  # 设置坐标轴坐标显示精确到小数点后1位
        y_Aix.setTickCount(11)
        y_Aix.setMinorTickCount(1)
        y_Aix.setTitleText('温度(℃)')
        charView.chart().setTitle("合格率")  # 设置标题

        # 3、创建曲线，添加数据坐标
        # 创建曲线
        series = QLineSeries()  # 创建曲线实例
        point_list = []
        for i in range(len(yList)):
            point = QPointF(i, yList[i])
            point_list.append(point)

        series.append(point_list)  # 折线添加坐标点
        series.setName("合格率曲线")  # 折线命名

        # 4、添加曲线至窗口
        charView.chart().addSeries(series)
        charView.show()
        # charView.setRenderHint(QPainter.RenderHint.Antialiasing)

        return charView

    def DrawPieChart(self,window,datas):
        # 创建QPieSeries对象，它用来存放饼图的数据
        series = QPieSeries()

        # append方法中的数字，代表的是权重，完成可以改成其它，如80,70,60等等
        for key in datas:
            series.append(key, datas[key])

        # 单独处理某个扇区
        slice = QPieSlice()

        # 这里要处理的是python项，是依据前面append的顺序，如果是处理C++项的话，那索引就是3
        slice = series.slices()[0]

        # 突出显示，设置颜色
        slice.setExploded(True)
        slice.setLabelVisible(True)
        slice.setPen(QPen(Qt.GlobalColor.red, 2))
        slice.setBrush(Qt.GlobalColor.red)

        # 创建QChart实例，它是PyQt5中的类
        chart = QChart()
        # QLegend类是显示图表的图例，先隐藏掉
        chart.legend().hide()
        chart.addSeries(series)
        chart.createDefaultAxes()

        # 设置动画效果
        chart.setAnimationOptions(QChart.AnimationOption.SeriesAnimations)  # QChart.SeriesAnimations

        # 设置标题
        chart.setTitle("缺陷比例")
        chart.legend().setVisible(True)

        # 对齐方式
        chart.legend().setAlignment(Qt.AlignmentFlag.AlignBottom)

        # 创建ChartView，它是显示图表的控件
        chartview = QChartView(chart,window)
        chartview.setGeometry(0, 0, 320, 320)
        # chartview.setRenderHint(QPainter.RenderHint.Antialiasing)  # QPainter.Antialiasing

        #chartview.setParent(window)
        #window.set(chartview)

        chartview.show()

        chartview.setRenderHint(QPainter.RenderHint.Antialiasing)  # QPainter.Antialiasing

        return chartview

    def base64_to_img(self, base64_str):
        # 传入为RGB格式下的base64，传出为RGB格式的numpy矩阵
        byte_data = base64.b64decode(base64_str)  # 将base64转换为二进制
        encode_image = np.asarray(bytearray(byte_data), dtype="uint8")  # 二进制转换为一维数组
        img_array = cv2.imdecode(encode_image, cv2.IMREAD_COLOR)  # 用cv2解码为三通道矩阵
        img_array = cv2.cvtColor(img_array, cv2.COLOR_BGR2RGB)  # BGR2RGB
        return img_array

    def DetectImage(self, Data):
        # self.Data = {'mainImage': '', 'defectImage': [], 'data': {'percent': 100, 'Except': {'冗余': 0, '缺失': 0, '精度不足': 0}, 'time': 0, 'count': 0, 'error': 0, 'ok': 0}, 'index': 0, 'status': 'wait'}
        mainImage = Data['mainImage']
        defectImages = Data['defectImage']
        data = Data['data']
        self.label.setText('PCB检测状态展示板-检测任务开始')
        QApplication.processEvents()
        Files = [mainImage]+defectImages
        for i in range(len(Files)): # Files[0]为零件整体图像，其余为错误图像
            file = Files[i]
            print(type(file))
            if len(file) != 0:
                file = self.base64_to_img(file)
                # file = base64.b64decode(file)
                frame = QImage(file.data, file.shape[1], file.shape[0], file.shape[1] * 3, QImage.Format.Format_BGR888)
            else:
                frame = QImage(file)
            # frame = QImage(file)

            pix = QPixmap.fromImage(frame)
            if(i==0):
                pix = pix.scaled(700, 700)
            else:
                pix = pix.scaled(215, 215)
            item = QGraphicsPixmapItem(pix)
            scene = QGraphicsScene()
            scene.addItem(item)
            item = 'defectView_{}'.format(i)
            defectView = self.__getattribute__(item)
            defectView.setScene(scene)
            QApplication.processEvents()
        print(data['percent'])
        self.drawCurve(self.historyView_2,data['percent'])
        QApplication.processEvents()
        self.DrawPieChart(self.historyView_1,data['Except'])
        QApplication.processEvents()
        self.label.setText('PCB检测状态展示板-等待新任务')
        QApplication.processEvents()
        self.http.post(self.url, json=json.dumps(self.data))



if __name__ == "__main__":
    try:
        import sys,os
        # def base_path(path):
        #     if getattr(sys, 'frozen', None):
        #         basedir = sys._MEIPASS
        #     else:
        #         basedir = os.path.dirname(__file__)
        #     return os.path.join(basedir, path)
        #
        # #global mainUI
        #
        # tmd = base_path('')
        # os.chdir(tmd)  # 先把工作路径变成解压路径
        # print(sys.argv)
        app = QApplication(sys.argv)
        DialogWindow = BorderlessWindow()
        mainUI = ImageView_Dialog()
        mainUI.setupUi(DialogWindow)
        DialogWindow.setup_ui()


        #ui.DetectImage(1)
        DialogWindow.show()

        resp = app.exec()
        sys.exit(resp)
    except Exception as e:
        print(e)
        os.system("pause")
