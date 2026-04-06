import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from common import recv_exactly, unpack_sensor_data
import socket

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(('127.0.0.1', 8888))
server.listen(5)
print("Case1 Server: waiting for one client...")

conn, addr = server.accept()
print(f"Client {addr} connected")
try:
    while True:
        len_bytes = recv_exactly(conn, 4)
        msg_len = int.from_bytes(len_bytes, 'little')
        data = recv_exactly(conn, msg_len)
        temp, hum, batt = unpack_sensor_data(data)
        print(f"Received: {temp:.1f}C, {hum}%, Battery low={batt}")
except ConnectionError:
    print("Client disconnected")
finally:
    conn.close()
    server.close()