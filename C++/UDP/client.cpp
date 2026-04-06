#include <iostream>
#include <cstring>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>
#include <cstdint>

//  float <-> bytes 
void float_to_bytes(float value, uint8_t out[4]) {
    uint32_t bits;
    memcpy(&bits, &value, sizeof(bits));
    out[0] = (bits >> 0) & 0xFF;
    out[1] = (bits >> 8) & 0xFF;
    out[2] = (bits >> 16) & 0xFF;
    out[3] = (bits >> 24) & 0xFF;
}

//  pack sensor data 
void pack_sensor_data(float temp, uint8_t hum, bool batt_low, uint8_t out[7]) {
    float_to_bytes(temp, out);
    out[4] = hum;
    out[5] = batt_low ? 1 : 0;
    out[6] = 0;
}

int main() {
    int sock = socket(AF_INET, SOCK_DGRAM, 0);
    if (sock < 0) {
        std::cerr << "Socket creation failed" << std::endl;
        return 1;
    }

    struct sockaddr_in server_addr;
    memset(&server_addr, 0, sizeof(server_addr));
    server_addr.sin_family = AF_INET;
    server_addr.sin_port = htons(9999);
    inet_pton(AF_INET, "127.0.0.1", &server_addr.sin_addr);

    float temp = 23.5f;
    uint8_t hum = 65;
    bool batt_low = false;

    uint8_t packet[7];
    pack_sensor_data(temp, hum, batt_low, packet);

    sendto(sock, packet, 7, 0, (struct sockaddr*)&server_addr, sizeof(server_addr));
    std::cout << "Sent 7 bytes: ";
    for (int i = 0; i < 7; i++) {
        printf("%02X ", packet[i]);
    }
    std::cout << std::endl;

    close(sock);
    return 0;
}