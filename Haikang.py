# -- coding: utf-8 --
import sys
from ctypes import *
import os

# print(os.path.abspath(__file__))
# sys.path.append(os.path.curdir)

MvCamCtrldll = WinDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), "MvImport\\MvCameraControl.dll"))
# from MvCameraControl_class import *
# from PLC import connectPlc,writeSignal,readSignal,writeSignalPA

def get_localImg():
    import cv2
    print('执行拍摄')
    img = cv2.imread(r'C:\Users\TJZ\Desktop\Work\DianZiWuSuo\PCBImage\7-28\Image\Image_20230728153539354.bmp')
    return img

def detect_mvs(url = 'http://192.168.10.194:2080/detect',file_path = './cap.jpg',out_file = './out.jpg'):
    import requests,pickle,cv2
    with open(file_path, 'rb') as file:
        files = {'image': ('image.jpg', file)}
        response = requests.post(url, files=files)



    response = pickle.loads(response.content)

    cv2.imwrite(out_file,response[0]['img'])

    print('图像识别已完成')

    return response[0]['resault']

def disconnectCamera(cam):
    # ch:停止取流 | en:Stop grab image
    ret = cam.MV_CC_StopGrabbing()
    if ret != 0:
        print("stop grabbing fail! ret[0x%x]" % ret)
        sys.exit()

    # ch:关闭设备 | Close device
    ret = cam.MV_CC_CloseDevice()
    if ret != 0:
        print("close deivce fail! ret[0x%x]" % ret)
        sys.exit()

    # ch:销毁句柄 | Destroy handle
    ret = cam.MV_CC_DestroyHandle()


def connectCamera():
    deviceList = MV_CC_DEVICE_INFO_LIST()
    tlayerType = MV_GIGE_DEVICE | MV_USB_DEVICE

    # ch:枚举设备 | en:Enum device
    ret = MvCamera.MV_CC_EnumDevices(tlayerType, deviceList)
    if ret != 0:
        print("enum devices fail! ret[0x%x]" % ret)
        sys.exit()

    if deviceList.nDeviceNum == 0:
        print("find no device!")
        sys.exit()

    print("find %d devices!" % deviceList.nDeviceNum)

    for i in range(0, deviceList.nDeviceNum):
        mvcc_dev_info = cast(deviceList.pDeviceInfo[i], POINTER(MV_CC_DEVICE_INFO)).contents
        if mvcc_dev_info.nTLayerType == MV_GIGE_DEVICE:
            print("\ngige device: [%d]" % i)
            strModeName = ""
            for per in mvcc_dev_info.SpecialInfo.stGigEInfo.chModelName:
                strModeName = strModeName + chr(per)
            print("device model name: %s" % strModeName)

            nip1 = ((mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0xff000000) >> 24)
            nip2 = ((mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0x00ff0000) >> 16)
            nip3 = ((mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0x0000ff00) >> 8)
            nip4 = (mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0x000000ff)
            print("current ip: %d.%d.%d.%d\n" % (nip1, nip2, nip3, nip4))
        elif mvcc_dev_info.nTLayerType == MV_USB_DEVICE:
            print("\nu3v device: [%d]" % i)
            strModeName = ""
            for per in mvcc_dev_info.SpecialInfo.stUsb3VInfo.chModelName:
                if per == 0:
                    break
                strModeName = strModeName + chr(per)
            print("device model name: %s" % strModeName)

            strSerialNumber = ""
            for per in mvcc_dev_info.SpecialInfo.stUsb3VInfo.chSerialNumber:
                if per == 0:
                    break
                strSerialNumber = strSerialNumber + chr(per)
            print("user serial number: %s" % strSerialNumber)

    nConnectionNum = 0

    if int(nConnectionNum) >= deviceList.nDeviceNum:
        print("intput error!")
        sys.exit()

    # ch:创建相机实例 | en:Creat Camera Object
    cam = MvCamera()

    # ch:选择设备并创建句柄 | en:Select device and create handle
    stDeviceList = cast(deviceList.pDeviceInfo[int(nConnectionNum)], POINTER(MV_CC_DEVICE_INFO)).contents

    ret = cam.MV_CC_CreateHandle(stDeviceList)
    if ret != 0:
        print("create handle fail! ret[0x%x]" % ret)
        sys.exit()

    # ch:打开设备 | en:Open device
    ret = cam.MV_CC_OpenDevice(MV_ACCESS_Exclusive, 0)
    if ret != 0:
        print("open device fail! ret[0x%x]" % ret)
        sys.exit()

    # ch:探测网络最佳包大小(只对GigE相机有效) | en:Detection network optimal package size(It only works for the GigE camera)
    if stDeviceList.nTLayerType == MV_GIGE_DEVICE:
        nPacketSize = cam.MV_CC_GetOptimalPacketSize()
        if int(nPacketSize) > 0:
            ret = cam.MV_CC_SetIntValue("GevSCPSPacketSize", nPacketSize)
            if ret != 0:
                print("Warning: Set Packet Size fail! ret[0x%x]" % ret)
        else:
            print("Warning: Get Packet Size fail! ret[0x%x]" % nPacketSize)

    # ch:设置触发模式为off | en:Set trigger mode as off
    ret = cam.MV_CC_SetEnumValue("TriggerMode", MV_TRIGGER_MODE_ON)
    if ret != 0:
        print("set trigger mode fail! ret[0x%x]" % ret)
        sys.exit()

    # ch:开始取流 | en:Start grab image
    ret = cam.MV_CC_StartGrabbing()
    if ret != 0:
        print("start grabbing fail! ret[0x%x]" % ret)
        sys.exit()

    return cam

def stopGrabbing(cam):
    # step5 停止取流
    ret = cam.MV_CC_StopGrabbing()
    print("stopped steaming")

    # step6 关闭设备
    ret = cam.MV_CC_CloseDevice()
    print("closed device")

    # step7 销毁句柄
    ret = cam.MV_CC_DestroyHandle()
    print("destroyed handle")

def imageFromCamera(cam,file_path):
    # ch:获取数据包大小 | en:Get payload size
    stParam = MVCC_INTVALUE()
    memset(byref(stParam), 0, sizeof(MVCC_INTVALUE))

    ret = cam.MV_CC_GetIntValue("PayloadSize", stParam)
    if ret != 0:
        print("get payload size fail! ret[0x%x]" % ret)
        sys.exit()

    nPayloadSize = stParam.nCurValue

    stDeviceList = MV_FRAME_OUT_INFO_EX()
    memset(byref(stDeviceList), 0, sizeof(stDeviceList))
    data_buf = (c_ubyte * nPayloadSize)()

    ret = cam.MV_CC_GetOneFrameTimeout(byref(data_buf), nPayloadSize, stDeviceList, 1000)

    if ret == 0:
        print("get one frame: Width[%d], Height[%d], nFrameNum[%d]" % (
            stDeviceList.nWidth, stDeviceList.nHeight, stDeviceList.nFrameNum))
        printtime()

        nRGBSize = stDeviceList.nWidth * stDeviceList.nHeight * 3
        stConvertParam = MV_SAVE_IMAGE_PARAM_EX()
        stConvertParam.nWidth = stDeviceList.nWidth
        stConvertParam.nHeight = stDeviceList.nHeight
        stConvertParam.pData = data_buf
        stConvertParam.nDataLen = stDeviceList.nFrameLen
        stConvertParam.enPixelType = stDeviceList.enPixelType
        stConvertParam.nImageLen = stConvertParam.nDataLen
        stConvertParam.nJpgQuality = 70
        stConvertParam.enImageType = MV_Image_Jpeg
        stConvertParam.pImageBuffer = (c_ubyte * nRGBSize)()
        stConvertParam.nBufferSize = nRGBSize
        # ret = cam.MV_CC_ConvertPixelType(stConvertParam)
        print(stConvertParam.nImageLen)
        ret = cam.MV_CC_SaveImageEx2(stConvertParam)
        if ret != 0:
            print("convert pixel fail ! ret[0x%x]" % ret)
            del data_buf
            sys.exit()

        file_open = open(file_path.encode('ascii'), 'wb+')
        img_buff = (c_ubyte * stConvertParam.nImageLen)()
        cdll.msvcrt.memcpy(byref(img_buff), stConvertParam.pImageBuffer, stConvertParam.nImageLen)
        file_open.write(img_buff)
    else:
        print("Error: get frame fail! ret[0x%x]" % ret)

    print("Save Image succeed!")
    del data_buf

def printtime():
    from datetime import datetime
    now = datetime.now()
    formatted = now.strftime("%m-%d %H:%M:%S:%f")[:-2]
    print(formatted)


# detect_mvs(url='http://192.168.10.194:2080/detect')
# exit(1)

if __name__ == "__main__":
    # cam = connectCamera()
    # plc = connectPlc()
    img_dir = ['./originalImg', '/resultImg']
    for path in img_dir:
        if not os.path.exists(path):
            os.makedirs(path)
    id=0
    cd =0
    while (True):
        signal= True
        # signal = readSignal(plc)
        if(signal == True): #拍照信号
            print('接收到plc信号')
            printtime()
            # writeSignal(plc, False, False, False)
            print('已置空M信号，开始拍照并进行检测')
            printtime()

            file_path = './originalImg/tmp_{}.jpg'.format(cd)
            out_file = './resultImg/detect_{}.jpg'.format(cd)
            # imageFromCamera(cam,file_path) # 实际检测
            file_path = r'E:\WORK\o_img.PNG'
            print('完成拍照，开始检测')
            printtime()

            resp = detect_mvs(url='http://192.168.10.194:2080/detect', file_path=file_path,out_file=out_file)
            cd+=1
            if(len(resp) == 0):
                print('完成检测，零件正常')
                # writeSignal(plc, 1, 0, 0)
            else:
                print('完成检测，零件存在缺陷{}'.format(resp))
                # writeSignal(plc,1,0,1)
        else:
            if (id % 5000 == 0):
                print('[{}]等待plc信号'.format(id))

            import time
            time.sleep(0.001)

        id+=1

    # stopGrabbing(cam)







