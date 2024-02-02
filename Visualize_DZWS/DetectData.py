import cv2



class DictToClass(object):
    def __init__(self, _obj):
        if _obj:
            # _obj = eval(_obj)
            # self.__dict__.update()
            self.__dict__.update(_obj)  # 获取更新的dict数据

def toJson(from_class):
    tc_dict = vars(from_class)
    return tc_dict  # 字典形式返回对象属性值

def fromJson(from_json):
    to_class = DictToClass(from_json)
    return to_class   # HTTP中数据以JSON格式传递，这里是获取更新的Json数据并转为字典？


# def update_Data(Data, detection_error):
#     all_error_num = 0
#     Data['count'] += 1
#     for error in detection_error.keys(): # detectio_error = {"missing": [], "size_error": [], "unnecessary": [], "precision":[]}
#         num = len(detection_error[error]) # 当前缺陷的个数
#         if error == "missing":
#             if num != 0:
#                 Data['Except']['缺失'] += num
#                 all_error_num += num
#         if error == "size_error":
#             if num != 0:
#                 Data['Except']['冗余'] += num
#                 all_error_num += num
#         if error == "unnecessary":
#             if num != 0:
#                 Data['Except']['冗余'] += num
#                 all_error_num += num
#         if error == "precision":
#             if num != 0:
#                 Data['Except']['精度不足'] += num
#                 all_error_num += num
#     if all_error_num == 0:
#         Data['ok'] += 1
#     else:
#         Data['error'] += 1
#     Data['percent'] = (int(Data['ok'] / Data['count'])) * 100

class MyData:
    def __init__(self):
        self.percent= [0]  # 合格率

        self.Except = {"缺胶": 0, "变形": 0,"少量变形": 0}
        self.time = 0  # 记录系统运行时间、已识别零件个数、问题零件、无问题零件
        self.count = 0
        self.error = 0
        self.ok = 0


    # def add(self,detection_error):
    #     self.count += 1
    #     all_error_num = 0
    #     for error in detection_error.keys(): # detectio_error = {"missing": [], "size_error": [], "unnecessary": [], "precision":[]}
    #         num = len(detection_error[error]) # 当前缺陷的个数
    #         if error == "missing":
    #             if num != 0:
    #                 self.Except['缺失'] += num
    #                 all_error_num += num
    #         if error == "size_error":
    #             if num != 0:
    #                 self.Except['冗余'] += num
    #                 all_error_num += num
    #         if error == "unnecessary":
    #             if num != 0:
    #                 self.Except['冗余'] += num
    #                 all_error_num += num
    #         if error == "precision":
    #             if num != 0:
    #                 self.Except['精度不足'] += num
    #                 all_error_num += num
    #     if all_error_num == 0:
    #         self.ok += 1
    #     else:
    #         self.error += 1
    #     self.percent = (self.ok / self.count) * 100

