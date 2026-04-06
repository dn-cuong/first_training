#include <iostream>
#include <cstring>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>
#include <pthread.h>
#include <cstdint>

// structure to pass to thread
struct ClientInfo {
    int sock;
    struct sockaddr_in addr;
};

//  unpack sensor data 
float bytes_to_float(const uint8_t bytes[4]) {
    uint32_t bits = (bytes[0] << 0) | (bytes[1] << 8) |
                    (bytes[2] << 16) | (bytes[3] << 24);
    float value;
    memcpy(&value, &bits, sizeof(value));
    return value;
}

void unpack_sensor_data(const uint8_t data[7], float& temp, uint8_t& hum, bool& batt_low) {
    temp = bytes_to_float(data);
    hum = data[4];
    batt_low = (data[5] & 1) != 0;
}

//  recv exactly 
bool recv_exactly(int sock, uint8_t* buffer, size_t len) {
    size_t received = 0;
    while (received < len) {
        ssize_t n = recv(sock, buffer + received, len - received, 0);
        if (n <= 0) return false;
        received += n;
    }
    return true;
}

//  thread function 
void* handle_client(void* arg) {
    ClientInfo* info = (ClientInfo*)arg;
    int client_sock = info->sock;
    struct sockaddr_in client_addr = info->addr;
    delete info;   // free the allocated structure

    while (true) {
        uint8_t len_buf[4];
        if (!recv_exactly(client_sock, len_buf, 4)) {
            std::cout << "Client " << inet_ntoa(client_addr.sin_addr)
                      << ":" << ntohs(client_addr.sin_port)
                      << " disconnected or error reading length" << std::endl;
            break;
        }
        uint32_t payload_len = (len_buf[0] << 0) | (len_buf[1] << 8) |
                               (len_buf[2] << 16) | (len_buf[3] << 24);
        if (payload_len != 7) {
            std::cerr << "Unexpected payload length: " << payload_len << std::endl;
            break;
        }
        uint8_t payload[7];
        if (!recv_exactly(client_sock, payload, 7)) {
            std::cout << "Error reading payload from "
                      << inet_ntoa(client_addr.sin_addr)
                      << ":" << ntohs(client_addr.sin_port) << std::endl;
            break;
        }
        float temp;
        uint8_t hum;
        bool batt_low;
        unpack_sensor_data(payload, temp, hum, batt_low);
        std::cout << "Received from " << inet_ntoa(client_addr.sin_addr)
                  << ":" << ntohs(client_addr.sin_port)
                  << ": temp=" << temp << "C, hum=" << (int)hum
                  << ", batt_low=" << batt_low << std::endl;
    }
    close(client_sock);
    return nullptr;
}

int main() {
    int server_sock = socket(AF_INET, SOCK_STREAM, 0);
    if (server_sock < 0) {
        perror("socket");
        return 1;
    }

    struct sockaddr_in server_addr;
    memset(&server_addr, 0, sizeof(server_addr));
    server_addr.sin_family = AF_INET;
    server_addr.sin_addr.s_addr = INADDR_ANY;
    server_addr.sin_port = htons(8888);

    if (bind(server_sock, (struct sockaddr*)&server_addr, sizeof(server_addr)) < 0) {
        perror("bind");
        close(server_sock);
        return 1;
    }

    if (listen(server_sock, 5) < 0) {
        perror("listen");
        close(server_sock);
        return 1;
    }
    std::cout << "TCP server listening on port 8888" << std::endl;

    while (true) {
        struct sockaddr_in client_addr;
        socklen_t client_len = sizeof(client_addr);
        int client_sock = accept(server_sock, (struct sockaddr*)&client_addr, &client_len);
        if (client_sock < 0) {
            perror("accept");
            continue;
        }
        std::cout << "New client connected from " << inet_ntoa(client_addr.sin_addr)
                  << ":" << ntohs(client_addr.sin_port) << std::endl;

        // allocate structure to pass both socket and address
        ClientInfo* info = new ClientInfo;
        info->sock = client_sock;
        info->addr = client_addr;
        pthread_t tid;
        pthread_create(&tid, nullptr, handle_client, info);
        pthread_detach(tid);
    }

    close(server_sock);
    return 0;
}