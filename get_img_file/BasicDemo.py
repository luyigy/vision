# -- coding: utf-8 --
# import sys
# import sys, os
# sys.path.append("../MvImport")
# from PIL import Image,ImageTk
import time

from get_img_file.MvCameraControl_class import *
from get_img_file.CamOperation_class import *


# 获取选取设备信息的索引，通过[]之间的字符去解析
def TxtWrapBy(start_str, end, all):

    start = all.find(start_str)
    if start >= 0:
        start += len(start_str)
        end = all.find(end, start)
        if end >= 0:
            return all[start:end].strip()


# 将返回的错误码转换为十六进制显示
def ToHexStr(num):
    chaDic = {10: 'a', 11: 'b', 12: 'c', 13: 'd', 14: 'e', 15: 'f'}
    hexStr = ""
    if num < 0:
        num = num + 2**32
    while num >= 16:
        digit = num % 16
        hexStr = chaDic.get(digit, str(digit)) + hexStr
        num //= 16
    hexStr = chaDic.get(num, str(num)) + hexStr
    return hexStr



global deviceList
deviceList = MV_CC_DEVICE_INFO_LIST()
global tlayerType
tlayerType = MV_GIGE_DEVICE | MV_USB_DEVICE
global cam
cam = MvCamera()
global nSelCamIndex
nSelCamIndex = 0
global obj_cam_operation
obj_cam_operation = 0
global b_is_run
b_is_run = False

# ch:枚举相机 | en:enum devices
def enum_devices():
    global deviceList
    global obj_cam_operation
    deviceList = MV_CC_DEVICE_INFO_LIST()
    tlayerType = MV_GIGE_DEVICE | MV_USB_DEVICE
    ret = MvCamera.MV_CC_EnumDevices(tlayerType, deviceList)
    if ret != 0:
        print('show error', 'enum devices fail! ret = ' + ToHexStr(ret))

    if deviceList.nDeviceNum == 0:
        print('show info', 'find no device!')

    print("Find %d devices!" % deviceList.nDeviceNum)

    devList = []
    for i in range(0, deviceList.nDeviceNum):
        mvcc_dev_info = cast(deviceList.pDeviceInfo[i], POINTER(MV_CC_DEVICE_INFO)).contents
        if mvcc_dev_info.nTLayerType == MV_GIGE_DEVICE:
            print("\ngige device: [%d]" % i)
            chUserDefinedName = ""
            for per in mvcc_dev_info.SpecialInfo.stGigEInfo.chUserDefinedName:
                if 0 == per:
                    break
                chUserDefinedName = chUserDefinedName + chr(per)
            print("device model name: %s" % chUserDefinedName)

            nip1 = ((mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0xff000000) >> 24)
            nip2 = ((mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0x00ff0000) >> 16)
            nip3 = ((mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0x0000ff00) >> 8)
            nip4 = (mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0x000000ff)
            print("current ip: %d.%d.%d.%d\n" % (nip1, nip2, nip3, nip4))
            devList.append("["+str(i)+"]GigE: " + chUserDefinedName + "(" + str(nip1)+"."+str(nip2)+"."
                              + str(nip3) + "." + str(nip4) + ")")
        elif mvcc_dev_info.nTLayerType == MV_USB_DEVICE:
            print("\nu3v device: [%d]" % i)
            chUserDefinedName = ""
            for per in mvcc_dev_info.SpecialInfo.stUsb3VInfo.chUserDefinedName:
                if per == 0:
                    break
                chUserDefinedName = chUserDefinedName + chr(per)
            print("device model name: %s" % chUserDefinedName)

            strSerialNumber = ""
            for per in mvcc_dev_info.SpecialInfo.stUsb3VInfo.chSerialNumber:
                if per == 0:
                    break
                strSerialNumber = strSerialNumber + chr(per)
            print("user serial number: %s" % strSerialNumber)
            devList.append("["+str(i)+"]USB: " + chUserDefinedName + "(" + str(strSerialNumber) + ")")

# ch:打开相机 | en:open devices
def open_device():

    global deviceList
    global nSelCamIndex
    global obj_cam_operation
    global b_is_run
    if True == b_is_run:
        print('show info', 'Camera is Running!')
        return
    obj_cam_operation = CameraOperation(cam, deviceList, nSelCamIndex)
    ret = obj_cam_operation.Open_device()
    if 0 != ret:
        b_is_run = False
    else:
        b_is_run = True

# ch:开始取流 | en:Start grab imageq
def start_grabbing():
    global obj_cam_operation
    numpy_img = obj_cam_operation.Start_grabbing()
    return numpy_img

# ch:停止取流 | en:Stop grab image
def stop_grabbing():
    global obj_cam_operation
    obj_cam_operation.Stop_grabbing()

# ch:关闭相机 | en:open devices
def close_device():
    global b_is_run
    global obj_cam_operation
    obj_cam_operation.Close_device()
    b_is_run = False

# ch:设置触发模式 | en:set trigger mode
def set_triggermode():
    global obj_cam_operation
    strMode = 'continuous'
    # strMode = 'triggermode'
    obj_cam_operation.Set_trigger_mode(strMode)

if __name__ == '__main__':
    start1 = time.time()
    enum_devices()
    open_device()
    set_triggermode()
    end1 = time.time()
    print("设备初始化时间：{}".format(end1 - start1))
    start2 = time.time()
    numpy_img = start_grabbing()
    end2 = time.time()
    print("拍摄时间为：{}".format(end2-start2))
    cv2.imwrite(r'C:\Users\HP\Desktop\get_img_file\test.PNG', numpy_img)