import socket
import math
def pack_temperature(temp_celsius):
    """Convert float to 4 bytes (little-endian IEEE 754)."""
    # TODO: implement without struct
    sign = 0 if temp_celsius >= 0 else 1
    temp_abs = abs(temp_celsius)


    # find the exponent and mantissa
    exponent = math.floor(math.log2(temp_abs))
    mantissa = temp_abs / (2 ** exponent) - 1

    # bias the exponent
    exponent_biased = exponent + 127

    # convert to binary
    exponent_bits = exponent_biased & 0xFF
    mantissa_bits = int(mantissa * (2 ** 23)) & 0x7FFFFF

    # combine sign, exponent, and mantissa into 4 bytes
    bits = sign << 31 | exponent_bits << 23 | mantissa_bits

    return bits.to_bytes(4, byteorder='little')


def pack_humidity(humidity):
    """Return 1 byte (0-255)."""
    return bytes([humidity & 0xFF])

def pack_flags(battery_low):
    """Return 1 byte with bit0 = battery_low (0 or 1)."""
    return bytes([battery_low & 0x01])

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_addr = ('127.0.0.1', 9999)

    while True:
        inp = input("temp hum batt_low: ")
        if not inp: break
        t, h, b = inp.split()
        temp = float(t)
        hum = int(h)
        batt_low = int(b)

        packet = bytearray()
        packet.extend(pack_temperature(temp))   # 4 bytes
        packet.append(hum)                     # 1 byte 
        packet.extend(pack_flags(batt_low))    # 1 byte
        packet.append(0)                       # reserved

        sock.sendto(bytes(packet), server_addr)
        print(f"Sent {len(packet)} bytes: {packet.hex()}")
        print(packet)

if __name__ == '__main__':
    main()