from get_img_file.BasicDemo import *
import cv2


enum_devices()
open_device()
set_triggermode()
is_camopen = 0



def get_localImg():
    print('执行拍摄')
    img = cv2.imread(r'C:\Users\TJZ\Desktop\Work\DianZiWuSuo\PCBImage\7-28\Image\Image_20230728153539354.bmp')
    return img

def get_photo(save_path=None, img_num=None):
    print('执行拍摄')
    # img = cv2.imread(r'D:\server\server\o_img.PNG')
    start2 = time.time()
    numpy_img = start_grabbing()
    # stop_grabbing()
    end2 = time.time()
    try:
        if save_path and img_num:
            cv2.imwrite(os.path.join(save_path,'{}.PNG'.format(img_num)),numpy_img)
    except Exception as e:
        print("\n获取图像error:{}".format(e))
    print("拍摄时间为：{}".format(end2 - start2))
    return numpy_img

if __name__ == '__main__':
    get_photo()