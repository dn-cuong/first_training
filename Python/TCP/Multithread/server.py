import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from common import recv_exactly, unpack_sensor_data
import socket

def handle_client(conn, addr):
    print(f"[+] Thread started for {addr}")
    try:
        while True:
            # Read length prefix (4 bytes)
            len_bytes = recv_exactly(conn, 4)
            msg_len = int.from_bytes(len_bytes, 'little')
            # Read payload
            data = recv_exactly(conn, msg_len)
            temp, hum, batt = unpack_sensor_data(data)
            print(f"[{addr}] {temp:.1f}C, {hum}%, Batt low={batt}")
    except ConnectionError:
        print(f"[-] {addr} disconnected")
    finally:
        conn.close()
        print(f"[*] Connection to {addr} closed")

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(('127.0.0.1', 8888))
    server.listen(5)
    print("Case3 Server (multithread) running...")

    try:
        while True:
            conn, addr = server.accept()
            t = threading.Thread(target=handle_client, args=(conn, addr))
            t.start()
    except KeyboardInterrupt:
        print("\nServer shutting down...")
    finally:
        server.close()

if __name__ == "__main__":
    main()