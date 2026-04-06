import socket
import struct

socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
socket.bind(("127.0.0.1", 9999))


def convert_bytes_to_float(byte4):
    """Convert 4 bytes (little-endian) to Python float without struct."""
    bits = int.from_bytes(byte4, 'little')
    sign = (bits >> 31) & 1
    exponent = (bits >> 23) & 0xFF
    mantissa = bits & 0x7FFFFF
    
    if exponent == 0:
        # zero or subnormal
        if mantissa == 0:
            return 0.0
        else:
            value = mantissa / (2 ** 23) * (2 ** -126)
    elif exponent == 255:
        # inf or nan
        return float('inf') if mantissa == 0 else float('nan')
    else:
        value = (1 + mantissa / (2 ** 23)) * (2 ** (exponent - 127))
    
    return -value if sign else value


def get_temp(byte4):
    return convert_bytes_to_float(byte4)

def get_hum(byte1):
    return byte1 

def get_batt_low(byte1):
    return (byte1 >> 0) & 1

while True:
    data, addr = socket.recvfrom(1024)
    # print(convert_bytes_to_float(data[0:4]))


    # using struct (for reference)
    # temp, hum, batt_low = struct.unpack('<fBB', data[0:6])
    

    temp_bytes = data[0:4]
    hum_byte = data[4]
    flags_byte = data[5]
    reserved = data[6]
    
    temp = get_temp(temp_bytes)
    hum = get_hum(hum_byte)
    batt_low = get_batt_low(flags_byte)
    
    print(f"Received from {addr}:")
    print(f"  Temperature: {temp:.2f}°C")
    print(f"  Humidity: {hum}%")
    print(f"  Battery low: {bool(batt_low)}")
    print(f"  Reserved byte: {reserved} (should be 0)")
    print("-" * 40)