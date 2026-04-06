import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from common import  pack_sensor_data, add_length_prefix
import socket
import time

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(('127.0.0.1', 8888))

for i in range(5):
    payload = pack_sensor_data(20.0 + i, 50 + i, i % 2 == 0)
    packet = add_length_prefix(payload)
    client.send(packet)
    print(f"Sent #{i}: {20+i}C, {50+i}%, batt_low={i%2==0}")
    time.sleep(2)

client.close()