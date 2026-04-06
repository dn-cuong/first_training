import socket
import struct

socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

def main():
    while True:
        inp = input("temp hum batt_low: ")
        if not inp: break
        t, h, b = inp.split()
        temp = float(t)
        hum = int(h)
        batt_low = int(b)

        packet = struct.pack('<fBB', temp, hum, batt_low) + bytes([0])  

        socket.sendto(packet, ("127.0.0.1", 9999))
        print(f"Sent {len(packet)} bytes: {packet.hex()} in HEX, {packet} in bytes")

main()