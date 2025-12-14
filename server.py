import socket
from multiprocessing import Process
import os

# Конфигурация
MAIN_PORT = 5000
MIN_PORT = 5001
MAX_PORT = 5100
MAX_CLIENTS = 50

active_ports = set()
processes = []


def is_port_available(port: int) -> bool:
    try:
        test_socket = socket.socket()
        test_socket.bind(('localhost', port))
        test_socket.close()
        return True
    except:
        return False


def get_free_port() -> int:
    for port in range(MIN_PORT, MAX_PORT + 1):
        if port in active_ports:
            continue
        if not is_port_available(port):
            continue
        active_ports.add(port)
        return port
    raise Exception("Нет свободных портов")


def handle_client(port: int):
    try:
        sock = socket.socket()
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(('', port))
        sock.listen(1)

        print(f"Process {os.getpid()} слушает порт {port}")

        conn, addr = sock.accept()
        print(f"Клиент подключился: {addr}")

        while True:
            data = conn.recv(1024)
            if not data:
                print(f"Клиент {addr} отключился")
                break

            message = data.decode().strip()
            print("\n")
            print(f"[Клиент {addr}]: {message}")  # Выводим исходное сообщение клиента

            if message.upper() == "EXIT":
                print(f"Клиент {addr} запросил выход")
                conn.send(b"GOODBYE")
                break

            response = message.upper()  # Преобразуем в верхний регистр
            conn.send(response.encode())
            print(f"[Сервер -> клиент {addr}]: {response}")  # Выводим преобразованное сообщение

        conn.close()
        sock.close()

    except ConnectionResetError:
        print(f"Клиент {addr} разорвал соединение")
    except Exception as e:
        print(f"Ошибка: {e}")
    finally:
        if port in active_ports:
            active_ports.remove(port)
        print(f"Process {os.getpid()} завершен")


def main():
    server = socket.socket()
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(('0.0.0.0', MAIN_PORT))
    server.listen(5)

    print(f"Сервер запущен на порту {MAIN_PORT}")
    print(f"Доступные порты: {MIN_PORT}-{MAX_PORT}")

    try:
        while True:
            conn, addr = server.accept()
            print(f"\nНовый клиент: {addr}")

            processes[:] = [p for p in processes if p.is_alive()]

            if len(processes) >= MAX_CLIENTS:
                print("Сервер перегружен")
                conn.send(b"SERVER_BUSY")
                conn.close()
                continue

            try:
                port = get_free_port()
                print(f"Выделен порт: {port}")

                conn.send(f"CONNECT_TO:{port}".encode())
                conn.close()

                p = Process(target=handle_client, args=(port,))
                p.daemon = True
                p.start()
                processes.append(p)

                print(f"Активных клиентов: {len(processes)}")

            except Exception as e:
                print(f"Ошибка обработки: {e}")
                conn.close()

    finally:
        server.close()
        print("Сервер остановлен")


if __name__ == "__main__":
    main()