import socket
import math

# Manual bytes to float (little‑endian, IEEE 754 32‑bit) 
def bytes_to_float_manual(byte4):
    """Convert 4 bytes (little‑endian) to Python float without struct."""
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

def unpack_temperature(byte4):
    return bytes_to_float_manual(byte4)

def unpack_humidity(byte1):
    return byte1

def unpack_flags(byte1):
    return (byte1 >> 0) & 1

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(('127.0.0.1', 9999))
    print("Server listening on port 9999...")
    
    while True:
        data, addr = sock.recvfrom(1024)
        if len(data) != 7:
            print(f"Wrong size: {len(data)} bytes (expected 7)")
            continue
        
        temp_bytes = data[0:4]
        hum_byte = data[4]
        flags_byte = data[5]
        reserved = data[6]
        
        temp = unpack_temperature(temp_bytes)
        hum = unpack_humidity(hum_byte)
        batt_low = unpack_flags(flags_byte)
        
        print(f"Received from {addr}:")
        print(f"  Temperature: {temp:.2f}°C")
        print(f"  Humidity: {hum}%")
        print(f"  Battery low: {bool(batt_low)}")
        print(f"  Reserved byte: {reserved} (should be 0)")
        print("-" * 40)

if __name__ == "__main__":
    main()