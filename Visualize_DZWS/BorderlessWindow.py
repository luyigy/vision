from PyQt6.QtCore import Qt
from PyQt6 import QtGui,QtCore
from PyQt6.QtGui import QEnterEvent
from PyQt6.QtWidgets import QApplication, QPushButton, QWidget
import sys,win32gui
import json
import os

class BorderlessWindow(QWidget):
    move_Flag = False
    Window_Width = 640
    Window_Length = 640
    Window_Title = "注塑零件检测状态展示板."
    def __init__(self):
        # 窗体
        super().__init__()


    def setup_ui(self):
        self.setWindowTitle(self.Window_Title)
        self.Title_Button()
        self.resize(self.Window_Width, self.Window_Length)
        self.setWindowFlag(QtCore.Qt.WindowType.FramelessWindowHint)
        # self.setWindowIcon(QIcon("43.png"))
        self.setWindowOpacity(1)

        try:
            geometryFile = os.path.dirname(os.path.realpath(sys.argv[0])) + '/geometry.json'
            with open(geometryFile,'r') as f:
                jsGeometry = f.read()
            if(jsGeometry!=''):
                geometry =json.loads(jsGeometry)
                QtGeometry = self.geometry()
                QtGeometry.setLeft(geometry['left'])
                QtGeometry.setRight(geometry['right'])
                QtGeometry.setBottom(geometry['bottom'])
                QtGeometry.setTop(geometry['top'])
                print(QtGeometry)
                self.setGeometry(QtGeometry)
        except Exception as e:
            pass
        self.oldGeometry = self.geometry()

    # 标题按钮
    def Title_Button(self):
        # 关闭按钮
        self.close_button = MyPushButton(self)
        self.close_button.setText("")
        self.close_button.setIcon(QtGui.QIcon("./datas/close.ico"))
        self.close_button.clicked.connect(self.close)

        # # 最大化按钮方法
        # def maximize_method():
        #     if self.isMaximized():
        #         self.showNormal()
        #         self.maximize_button.setText("最大化")
        #     else:
        #         self.showMaximized()
        #         self.maximize_button.setText("恢复")
        # # 最大化按钮
        # self.maximize_button = MyPushButton(self)
        # self.maximize_button.setText("最大化")
        # self.maximize_button.clicked.connect(maximize_method)
        #
        # 最小化按钮
        self.minimize_button = MyPushButton(self)
        self.minimize_button.setText("")
        self.minimize_button.setIcon(QtGui.QIcon("./datas/minimize.ico"))
        self.minimize_button.clicked.connect(self.showMinimized)


    def savetheGeometry(self):
        geometryFile = os.path.dirname(os.path.realpath(sys.argv[0]))+'/geometry.json'
        geometry = self.oldGeometry
        geometry = {'left':geometry.left(),'bottom':geometry.bottom(),'right':geometry.right(),'top':geometry.top()}
        with open(geometryFile,'w') as f:
            json.dump(geometry,f)

    def minShow(self):
        if(self.geometry().height()<10 and self.geometry().width()<10):
            print('缩小窗口-直接返回')
            return
        self.savetheGeometry()
        print('缩小窗口')
        self.oldGeometry = self.geometry()
        newGeometry = self.geometry()
        self.setMinimumSize(1,1)
        newGeometry.setWidth(1)
        newGeometry.setHeight(1)
        self.setGeometry(newGeometry)
        geometry = self.geometry()
        print(geometry)

    def maxShow(self):
        print('展开窗口')
        self.setGeometry(self.oldGeometry)

    def bindView(self,ViewDialog):
        self.ViewDialog = ViewDialog

    def closeEvent(self, event):
        #win32gui.SetParent(self.winId(), 0)
        self.savetheGeometry()
        print('close save')
        import sys
        #os.system("pause")
        sys.exit()      #exit未定义，需要导入sys

    def nativeEvent(self, eventType, message):  # 固定的写法
        return self.ViewDialog.nativeEvent( eventType, message)

    def resizeEvent(self,evt):
        self.close_button_x = self.width() - MyPushButton.btn_width - MyPushButton.side_margin
        self.close_button.move(self.close_button_x, MyPushButton.top_margin)

        # self.maximize_button_x = self.close_button_x - MyPushButton.btn_width - MyPushButton.side_margin
        # self.maximize_button.move(self.maximize_button_x, MyPushButton.top_margin)

        self.minimize_button_x = self.close_button_x - MyPushButton.btn_width - MyPushButton.side_margin
        self.minimize_button.move(self.minimize_button_x, MyPushButton.top_margin)

# 窗口移动
    def mousePressEvent(self,evt):
        # if evt.x() <= self.minimize_button_x and evt.y() <= (MyPushButton.bottom_margin + MyPushButton.btn_height):
        if evt.pos().x() <= self.minimize_button_x and evt.pos().y() <= 60:

            if evt.button() == Qt.MouseButton.LeftButton:
                self.move_Flag = True
                self.window_origin_x = self.x()
                self.window_origin_y = self.y()
                self.mouse_origin_x = QEnterEvent.globalPosition(evt).x()
                self.mouse_origin_y = QEnterEvent.globalPosition(evt).y()

    def mouseMoveEvent(self, evt):
        if self.move_Flag:
            self.mouse_des_x = QEnterEvent.globalPosition(evt).x()
            self.mouse_des_y =  QEnterEvent.globalPosition(evt).y()
            self.window_des_x = self.window_origin_x + self.mouse_des_x - self.mouse_origin_x
            self.window_des_y = self.window_origin_y + self.mouse_des_y - self.mouse_origin_y

            # 按照向量移动窗口
            self.move(self.window_des_x,self.window_des_y)

    def mouseReleaseEvent(self,evt):
        self.move_Flag = False


class MyPushButton(QPushButton):
    btn_width = 24
    btn_height = 24
    top_margin = 1
    side_margin = 0
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.resize(self.btn_width,self.btn_height)
        self.show()





if __name__ == '__main__':

    # 创建一个应用程序对象
    app = QApplication(sys.argv)

    window = Window()

    sys.exit(app.exec_())