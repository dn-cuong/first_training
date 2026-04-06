#include <iostream>
#include <cstring>
#include <sys/socket.h>
#include <netinet/in.h>
#include <unistd.h>
#include <cstdint>
#include <arpa/inet.h>



float bytes_to_float(const uint8_t bytes[4]) {
    uint32_t bits = (bytes[0] << 0) | (bytes[1] << 8) |
                    (bytes[2] << 16) | (bytes[3] << 24);
    float value;
    memcpy(&value, &bits, sizeof(value));
    return value;
}

//  unpack sensor data 
void unpack_sensor_data(const uint8_t data[7], float& temp, uint8_t& hum, bool& batt_low) {
    temp = bytes_to_float(data);
    hum = data[4];
    batt_low = (data[5] & 1) != 0;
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
    server_addr.sin_addr.s_addr = INADDR_ANY;
    server_addr.sin_port = htons(9999);

    if (bind(sock, (struct sockaddr*)&server_addr, sizeof(server_addr)) < 0) {
        std::cerr << "Bind failed" << std::endl;
        close(sock);
        return 1;
    }

    std::cout << "UDP sensor server listening on port 9999" << std::endl;

    uint8_t buffer[1024];
    struct sockaddr_in client_addr;
    socklen_t client_len = sizeof(client_addr);

    while (true) {
        int n = recvfrom(sock, buffer, sizeof(buffer), 0,
                         (struct sockaddr*)&client_addr, &client_len);
        if (n == 7) {
            float temp;
            uint8_t hum;
            bool batt_low;
            unpack_sensor_data(buffer, temp, hum, batt_low);
            std::cout << "Received from " << inet_ntoa(client_addr.sin_addr)
                      << ":" << ntohs(client_addr.sin_port)
                      << " -> temp=" << temp << "C, hum=" << (int)hum
                      << "%, batt_low=" << batt_low << std::endl;
        } else {
            std::cout << "Received " << n << " bytes (ignored)" << std::endl;
        }
    }

    close(sock);
    return 0;
}