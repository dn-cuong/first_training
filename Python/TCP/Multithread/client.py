import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import time
import socket
from common import pack_sensor_data, add_length_prefix, recv_exactly, unpack_sensor_data

def main():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect(('127.0.0.1', 8888))
    
    local_addr = client.getsockname()
    print(f"Client: {local_addr[0]}:{local_addr[1]}")

    for i in range(10):
        port = local_addr[1]
        temp = 20.0 + (port % 10) + i * 0.5
        hum = 50 + (port % 20) + i
        payload = pack_sensor_data(temp, hum, False)
        packet = add_length_prefix(payload)
        client.send(packet)
        print(f"Client {local_addr[1]}: sent #{i}: {temp:.1f}C, {hum}%")
        time.sleep(1)

    client.close()

if __name__ == "__main__":
    main()