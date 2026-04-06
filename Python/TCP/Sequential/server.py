import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from common import recv_exactly, unpack_sensor_data
import socket

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(('127.0.0.1', 8888))
    server.listen(5)
    print("Case2 Server: serving clients one by one (one message per client)")

    while True:
        conn, addr = server.accept()
        print(f"Connected by {addr}")
        try:
            # Read 4-byte length prefix
            len_bytes = recv_exactly(conn, 4)
            msg_len = int.from_bytes(len_bytes, 'little')
            # Read the payload
            data = recv_exactly(conn, msg_len)
            temp, hum, batt = unpack_sensor_data(data)
            print(f"  -> {temp:.1f}C, {hum}%, Battery low={batt}")
        except ConnectionError:
            print(f"  Error reading from {addr}")
        finally:
            conn.close()

if __name__ == "__main__":
    main()