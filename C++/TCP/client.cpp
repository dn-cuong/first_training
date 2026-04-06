#include <iostream>
#include <cstring>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>
#include <cstdint>
#include <cstdlib>
#include <ctime>

//  pack sensor data (little‑endian) 
void float_to_bytes(float value, uint8_t out[4]) {
    uint32_t bits;
    memcpy(&bits, &value, sizeof(bits));
    out[0] = (bits >> 0) & 0xFF;
    out[1] = (bits >> 8) & 0xFF;
    out[2] = (bits >> 16) & 0xFF;
    out[3] = (bits >> 24) & 0xFF;
}

void pack_sensor_data(float temp, uint8_t hum, bool batt_low, uint8_t out[7]) {
    float_to_bytes(temp, out);
    out[4] = hum;
    out[5] = batt_low ? 1 : 0;
    out[6] = 0;
}

void add_length_prefix(const uint8_t* payload, size_t len, uint8_t* out) {
    uint32_t length = len;
    out[0] = (length >> 0) & 0xFF;
    out[1] = (length >> 8) & 0xFF;
    out[2] = (length >> 16) & 0xFF;
    out[3] = (length >> 24) & 0xFF;
    memcpy(out + 4, payload, len);
}

int main() {
    srand(time(nullptr));
    int client_id = rand() % 10000;

    int sock = socket(AF_INET, SOCK_STREAM, 0);
    if (sock < 0) {
        perror("socket");
        return 1;
    }

    struct sockaddr_in server_addr;
    memset(&server_addr, 0, sizeof(server_addr));
    server_addr.sin_family = AF_INET;
    server_addr.sin_port = htons(8888);
    inet_pton(AF_INET, "127.0.0.1", &server_addr.sin_addr);

    if (connect(sock, (struct sockaddr*)&server_addr, sizeof(server_addr)) < 0) {
        perror("connect");
        close(sock);
        return 1;
    }

    std::cout << "Client " << client_id << " connected to server" << std::endl;

    for (int i = 0; i < 5; ++i) {
        float temp = 20.0f + (client_id % 10) + i * 0.5f;
        uint8_t hum = 50 + (client_id % 20) + i;
        bool batt_low = (i % 3 == 0);

        uint8_t payload[7];
        pack_sensor_data(temp, hum, batt_low, payload);

        uint8_t packet[11];
        add_length_prefix(payload, 7, packet);

        send(sock, packet, 11, 0);
        std::cout << "Client " << client_id << " sent: temp=" << temp 
                  << "C, hum=" << (int)hum << ", batt_low=" << batt_low << std::endl;

        sleep(1);
    }

    close(sock);
    return 0;
}