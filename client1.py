import socket


def main():
    host = ('localhost')
    main_port = 5000

    print("1. Подключаемся к главному серверу...")

    # 1. Получаем рабочий порт
    main_sock = socket.socket()
    main_sock.connect((host, main_port))
    data = main_sock.recv(1024).decode()
    main_sock.close()

    if not data.startswith("CONNECT_TO:"):
        print(f"Ошибка: {data}")
        return

    new_port = int(data.split(":")[1])
    print(f"2. Получен порт: {new_port}")

    # 2. Создаем постоянное соединение
    sock = socket.socket()
    sock.connect((host, new_port))
    print("3. Соединение установлено!")
    print("   Отправляйте сообщения. Для выхода: exit\n")

    try:
        while True:
            # 3. Отправляем сообщения
            msg = input("Ваше сообщение: ")

            # Отправляем
            sock.send(msg.encode())

            # Получаем ответ
            response = sock.recv(1024).decode()

            if msg.upper() == "EXIT":
                print(f"Сервер: {response}")
                break

            print(f"Сервер: {response}\n")

    except KeyboardInterrupt:
        print("\nПрервано пользователем")
        sock.send(b"EXIT")
        sock.recv(1024)
    except Exception as e:
        print(f"Ошибка: {e}")
    finally:
        sock.close()
        print("Соединение закрыто")


if __name__ == "__main__":
    main()