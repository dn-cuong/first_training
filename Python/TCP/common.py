import socket
import math
import threading
import time

# ------------------- Manual Float (IEEE 754, little‑endian) -------------------
def float_to_bytes_manual(value):
    """Convert float to 4 bytes (little‑endian)."""
    if value == 0.0:
        bits = 0
    else:
        sign = 0 if value > 0 else 1
        val = abs(value)
        exponent = math.floor(math.log2(val))
        mantissa = val / (2 ** exponent) - 1.0
        exp_bits = exponent + 127
        mantissa_bits = int(round(mantissa * (2 ** 23))) & 0x7FFFFF
        bits = (sign << 31) | (exp_bits << 23) | mantissa_bits
    return bits.to_bytes(4, 'little')

def bytes_to_float_manual(b4):
    """Convert 4 bytes (little‑endian) back to float."""
    bits = int.from_bytes(b4, 'little')
    sign = (bits >> 31) & 1
    exponent = (bits >> 23) & 0xFF
    mantissa = bits & 0x7FFFFF
    if exponent == 0:
        return 0.0
    elif exponent == 255:
        return float('inf')
    value = (1 + mantissa / (2 ** 23)) * (2 ** (exponent - 127))
    return -value if sign else value

# ------------------- Sensor Data (7 bytes) -------------------
def pack_sensor_data(temperature, humidity, battery_low):
    """Pack temp (float), humidity (0-100), battery_low (bool) into 7 bytes."""
    packet = bytearray()
    packet.extend(float_to_bytes_manual(temperature))  # 4 bytes
    packet.append(humidity & 0xFF)                     # 1 byte
    packet.append(1 if battery_low else 0)             # 1 byte flags (bit0)
    packet.append(0)                                   # reserved
    return bytes(packet)

def unpack_sensor_data(data):
    """Unpack 7 bytes to (temp, humidity, battery_low)."""
    if len(data) != 7:
        raise ValueError(f"Invalid data length: {len(data)}")
    temp = bytes_to_float_manual(data[0:4])
    humidity = data[4]
    battery_low = (data[5] & 1) == 1
    # data[6] is reserved, ignored
    return temp, humidity, battery_low

# ------------------- TCP Framing Helpers -------------------
def add_length_prefix(data):
    """Return length (4 bytes, little‑endian) + data."""
    length = len(data)
    return length.to_bytes(4, 'little') + data

def recv_exactly(sock, num_bytes):
    """Read exactly num_bytes from socket. Raise ConnectionError on failure."""
    data = bytearray()
    while len(data) < num_bytes:
        chunk = sock.recv(num_bytes - len(data))
        if not chunk:
            raise ConnectionError("Connection closed while reading")
        data.extend(chunk)
    return bytes(data)