import socket
import hashlib
import json
import os

DB_FILE = "users.json"
AVATAR_DIR = "avatars"

if not os.path.exists(AVATAR_DIR):
    os.makedirs(AVATAR_DIR)


def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            return json.load(f)
    return {}


def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f)


def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(('127.0.0.1', 4000))
    server.listen(5)
    print("Сервер запущен на 127.0.0.1:4000...")

    while True:
        conn, addr = server.accept()
        with conn:
            data = conn.recv(2048 * 1000)
            if not data: continue

            try:
                if data.startswith(b"UPLOAD_PHOTO"):
                    parts = data.split(b":", 2)
                    login = parts[1].decode('utf-8')
                    img_bytes = parts[2]

                    with open(f"{AVATAR_DIR}/{login}.png", "wb") as f:
                        f.write(img_bytes)
                    conn.send("SUCCESS:Фото сохранено".encode('utf-8'))

                elif data.startswith(b"GET_PHOTO"):
                    login = data.split(b":")[1].decode('utf-8')
                    path = f"{AVATAR_DIR}/{login}.png"
                    if os.path.exists(path):
                        with open(path, "rb") as f:
                            conn.send(f.read())
                    else:
                        conn.send(b"ERROR:No photo")

                else:
                    msg = data.decode('utf-8')
                    action, login, pwd_hash = msg.split(":")
                    db = load_db()

                    if action == "REG":
                        if login in db:
                            conn.send("ERROR:Пользователь уже существует".encode('utf-8'))
                        else:
                            db[login] = pwd_hash
                            save_db(db)
                            conn.send("SUCCESS:Регистрация успешна".encode('utf-8'))

                    elif action == "AUTH":
                        if login in db and db[login] == pwd_hash:
                            conn.send("SUCCESS:Вы вошли".encode('utf-8'))
                        else:
                            conn.send("ERROR:Неверный логин или пароль".encode('utf-8'))
            except Exception as e:
                print(f"Ошибка: {e}")
                conn.send(f"ERROR:Ошибка сервера".encode('utf-8'))


if __name__ == "__main__":
    start_server()