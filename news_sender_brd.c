//
// Created by Administrator on 2019/1/30.
//
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <sys/socket.h>
#include <sys/fcntl.h>

#define BUF_SIZE 30
void error_handling(const char *message);

int main(int argc, char *argv[])
{
    int send_sock;
    struct sockaddr_in broad_addr;
    int so_brd = 1;
    FILE *fp;
    char buf[BUF_SIZE];
    if (argc != 3) {
        printf("Usage: %s <BROADCAST_IP> <PORT>\n", argv[0]);
        exit(1);
    }

    send_sock = socket(PF_INET, SOCK_DGRAM, 0);
    if (send_sock < 0) error_handling("socket() error");
    memset(&broad_addr, 0, sizeof(broad_addr));
    broad_addr.sin_family = AF_INET;
    if (inet_pton(AF_INET, argv[1], &broad_addr.sin_addr) != 1)
        error_handling("inet_pton() error");
    broad_addr.sin_port = htons(atoi(argv[2]));

    if (setsockopt(send_sock, SOL_SOCKET, SO_BROADCAST, &so_brd, sizeof(so_brd)) < 0)
        error_handling("setsockopt() error");
    if ((fp = fopen("news.txt", "r")) == NULL) {
        error_handling("fopen() error");
    }

    while (fgets(buf, sizeof buf, fp) != NULL) {
        size_t length = strlen(buf);
        if (sendto(send_sock, buf, length, 0, (struct sockaddr *)&broad_addr, sizeof(broad_addr)) != (ssize_t)length)
            error_handling("sendto() error");
        sleep(2);
    }
    if (ferror(fp)) error_handling("fgets() error");
    fclose(fp);
    close(send_sock);
    return 0;
}

void error_handling(const char *message) {
    fputs(message, stderr);
    fputc('\n', stderr);
    exit(1);
}
