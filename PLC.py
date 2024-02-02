# coding=utf-8
import snap7
from snap7.util import *

#创建一个plc连接
def connectPlc(ip='192.168.0.5'):
    # 创建一个客户端对象
    plc = snap7.client.Client()
    plc.set_connection_type(2) # 连接类型 2 是基于 TCP/IP 的连接方式。
    # 建立连接 (IP地址, 排列槽数, 机架数, PLC类型)
    plc.connect(ip, 0, 1 )

    # 检查连接是否成功
    if plc.get_connected():
        print("连接成功！")
    else:
        print("连接失败！")

    return plc


def change_bit0(n, position, bit):
    """修改整数 n 的指定位为 0 或 1.

    参数:
        n: 需要修改的整数.
        position: 要修改的位位置 (从 0 开始，从右向左数).
        bit: 新的位值, 应该为 0 或 1.

    返回值:
        修改后的整数.
    """
    # 首先，检查 bit 是否为 0 或 1.
    if bit not in (0, 1):
        raise ValueError('bit 必须为 0 或 1')

    # 创建一个掩码，该掩码在指定位置有一个 1，其它位置都是 0.
    mask = 1 << position

    if bit == 0:
        # 如果 bit 为 0，我们想将指定位置的位清零.
        # 我们可以使用按位与运算（&），同时使用掩码的按位取反（~）.
        return n & ~mask
    else:
        # 如果 bit 为 1，我们想将指定位置的位设为 1.
        # 我们可以使用按位或运算（|）.
        return n | mask

def change_bit(n, position, bit):
    """修改整数或字节数组 n 的指定位为 0 或 1.

    参数:
        n: 需要修改的整数或字节数组.
        position: 要修改的位位置 (从 0 开始，从右向左数).
        bit: 新的位值, 应该为 True 或 False.

    返回值:
        修改后的整数或字节数组.
    """
    # 首先，检查 bit 是否为 True 或 False.
    if bit not in (True, False):
        raise ValueError('bit 必须为 True 或 False')

    # 创建一个掩码，该掩码在指定位置有一个 1，其它位置都是 0.
    mask = bytearray([1 << i for i in range(8)])
    mask[position // 8] ^= 1 << (position % 8)

    if bit == False:
        # 如果 bit 为 False，我们想将指定位置的位清零.
        # 我们可以使用按位与运算（&），同时使用掩码的按位取反（~）.
        n = bytearray(n)
        for i in range(len(n)):
            n[i] &= ~mask[i]
        return n
    else:
        # 如果 bit 为 True，我们想将指定位置的位设为 1.
        # 我们可以使用按位或运算（|）.
        n = bytearray(n)
        for i in range(len(n)):
            n[i] |= mask[i]
        return n


#cameraStatus 相机状态 True 正在拍照-识别
#detectStatus 检测状态 True 成功完成检测
#detectResults 检测结果 True 有异常
# 全部置为Fasle表示目前可以进行拍照检测
def writeSignal(plc,cameraStatus,detectStatus,detectResults):
    # 读取数据
    db_number = 0  # 数据块号
    start = 0      # 开始地址
    length = 1    # 读取长度
    result = plc.read_area(snap7.types.Areas.MK, db_number, start, length)

    # 设置M0.0-2
    #byte_value = result[0] & (cameraStatus << 0) & (detectStatus << 1)& (detectResults << 2)

    result = modify_bit(result[0],0,cameraStatus)
    result = modify_bit(result, 1, detectStatus)
    result = modify_bit(result, 2, detectResults)

    # 写入修改后的数据
    plc.write_area(snap7.types.Areas.MK, db_number, start, bytearray([result]))
    print('数据传输成功')

    return

def modify_bit(num, bit_position, value):
    """
    将 num 的第 bit_position 位设置为 value，并返回结果。
    其中，bit_position 从右往左数（即最低位为第 0 位）。
    如果 value 为 0，则将该位设置为 0；如果 value 为 1，则将该位设置为 1。
    """
    mask = 1 << bit_position   # 创建一个掩码，仅将指定位设为 1，其余位都为 0

    if value:
        # 要将该位设置为 1，使用按位或运算符
        new_num = num | mask
    else:
        # 要将该位设置为 0，使用按位与和按位取反运算符
        new_num = num & ~mask

    return new_num

def writeSignalPA(plc ,pos ,value):
    # 读取数据
    db_number = 0  # 数据块号
    start = 0      # 开始地址
    length = 1    # 读取长度
    result = plc.read_area(snap7.types.Areas.MK, db_number, start, length)

    print('写入前{}'.format(int.from_bytes(result, byteorder='big', signed=False)))

    result = modify_bit(result[0],pos,value)
    result = bytearray([result])

    print('写入后{}'.format(int.from_bytes(result, byteorder='big', signed=False)))

    # 写入修改后的数据
    plc.write_area(snap7.types.Areas.MK, db_number, 0,result)
    print('数据传输成功')

    return

def readSignal(plc):
    # 读取数据
    db_number = 0  # 数据块号
    start = 0      # 开始地址
    length = 1    # 读取长度
    data = plc.read_area(snap7.types.Areas.PA, db_number, start, length)

    # 解析数据
    value = get_bool(data,0,0)

    return value

def main():
    # 创建一个客户端对象
    plc = snap7.client.Client()
    plc.set_connection_type(2)
    # 建立连接 (IP地址, 排列槽数, 机架数, PLC类型)
    plc.connect('192.168.0.5', 0, 1 )

    # 检查连接是否成功
    if plc.get_connected():
        print("连接成功！")
    else:
        print("连接失败！")
        return

    # 读取数据
    db_number = 0  # 数据块号
    start = 0      # 开始地址
    length = 1    # 读取长度
    data = plc.read_area(snap7.types.Areas.PA, db_number, start, length)

    # 解析数据
    #value = get_int(data, 0)  # 解析从地址0开始的int数据
    value = get_bool(data,0,6)
    print(f"读取到的数据：{value}")

    # 关闭连接
    plc.disconnect()

def write():
    # 创建一个客户端对象
    plc = snap7.client.Client()
    plc.set_connection_type(2)
    # 建立连接 (IP地址, 排列槽数, 机架数, PLC类型)
    plc.connect('192.168.0.5', 0, 1 )

    # 检查连接是否成功
    if plc.get_connected():
        print("连接成功！")
    else:
        print("连接失败！")
        return

    # 读取数据
    db_number = 0  # 数据块号
    start = 0      # 开始地址
    length = 1    # 读取长度
    result = plc.read_area(snap7.types.Areas.MK, db_number, start, length)

    # 设置M0.0为True
    byte_value = result[0] & (1 << 0)  # 将第0位（从0开始计数）设置为1

    # 写入修改后的数据
    plc.write_area(snap7.types.Areas.MK, db_number, start, bytearray([byte_value]))
    print('数据传输成功')

    # 关闭连接
    plc.disconnect()

if __name__ == "__main__":
    write()
