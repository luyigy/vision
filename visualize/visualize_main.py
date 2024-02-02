import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, \
    QVBoxLayout, QHBoxLayout, QWidget, QPushButton, QFileDialog
from PyQt5.QtGui import QPixmap
# from PyQt5 import Qt


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Image Display")
        self.setGeometry(100, 100, 900, 720)

        # 创建主窗口中的布局
        main_layout = QHBoxLayout()
        right_widget = QWidget()
        self.right_VLayout = QVBoxLayout()
        right_widget.setLayout(self.right_VLayout)
        # 创建左侧的图像控件
        self.image_label = QLabel(self)
        self.image_label.setFixedSize(700, 700)
        self.image_label.setStyleSheet("border: 1px solid black;")  # 设置边框样式
        main_layout.addWidget(self.image_label)

        main_layout.addWidget(right_widget)

        # 创建多余的可视化控件
        self.visual_detect_label = QWidget()

        self.visual_detect_label.setFixedSize(200, 400)
        self.visual_detect_label.setStyleSheet("border: 1px solid black;")  # 设置边框样式

        # 创建右下侧存放按钮的控件
        self.button_label = QWidget()
        self.button_label.setFixedSize(200, 200)
        # self.button_label.setStyleSheet("border: 1px solid black;")  # 设置边框样式

        self.right_VLayout.addWidget(self.visual_detect_label)
        self.right_VLayout.addWidget(self.button_label)
        # main_layout.addWidget(self.image_label)
        # button_widget = QWidget(self)
        button_layout = QVBoxLayout()
        self.button_label.setLayout(button_layout)

        # 创建按钮
        load_button = QPushButton("Load Image")
        load_button.setFixedSize(180, 90)
        load_button.setStyleSheet("QPushButton:hover { background-color: lightblue; }")
        load_button.clicked.connect(self.load_image)
        button_layout.addWidget(load_button)

        # 设置主窗口的布局
        central_widget = QWidget(self)
        central_widget.setLayout(main_layout)

        self.setCentralWidget(central_widget)

    def load_image(self):
        print(1)
        directory_path = QFileDialog.getExistingDirectory(None, "选取文件夹", "C:/")  # 起始路径
        # 在这里加载图像，并显示在图像控件中
        # image_path = "path_to_image.jpg"  # 替换为实际图像的路径
        # pixmap = QPixmap(image_path)
        # if not pixmap.isNull():
        #     self.image_label.setPixmap(pixmap.scaled(700, 700,
        #                                              aspectRatioMode=Qt.AspectRatioMode.KeepAspectRatio))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
