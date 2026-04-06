import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from common import recv_exactly, unpack_sensor_data, pack_sensor_data, add_length_prefix
import socket

def main():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect(('127.0.0.1', 8888))

    # Create one sensor reading
    payload = pack_sensor_data(25.0, 60, False)
    packet = add_length_prefix(payload)   # 4-byte length + 7-byte data
    client.send(packet)
    print("Sent one sensor reading")
    client.close()

if __name__ == "__main__":
    main()