import hashlib
import tkinter as tk
from tkinter import messagebox, filedialog
import socket
from PIL import Image, ImageTk
import io


def get_password_hash(password):
    hash_object = hashlib.sha256(password.encode('utf-8'))
    return hash_object.hexdigest()


def clear_fields():
    entry_login.delete(0, tk.END)
    entry_pass.delete(0, tk.END)
    entry_login.focus_set()



def open_gallery_window(login):
    gallery = tk.Toplevel(root)
    gallery.title(f"Настройка профиля: {login}")
    gallery.geometry("300x200")

    def upload_photo():
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.png *.jpeg")])
        if file_path:
            try:
                with open(file_path, "rb") as f:
                    img_data = f.read()

                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.connect(('127.0.0.1', 4000))
                    s.send(f"UPLOAD_PHOTO:{login}:".encode('utf-8') + img_data)
                    res = s.recv(1024).decode('utf-8')
                    messagebox.showinfo("Сервер", res)
                    gallery.destroy()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить: {e}")

    tk.Label(gallery, text="Выберите фото для профиля").pack(pady=20)
    tk.Button(gallery, text="Найти фото на ПК", command=upload_photo).pack()


def show_user_avatar(login):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect(('127.0.0.1', 4000))
            s.send(f"GET_PHOTO:{login}".encode('utf-8'))

            img_data = s.recv(1048576)
            if img_data and not img_data.startswith(b"ERROR"):
                image = Image.open(io.BytesIO(img_data))
                image.thumbnail((100, 100))
                photo = ImageTk.PhotoImage(image)

                label_avatar.config(image=photo)
                label_avatar.image = photo
    except:
        pass



def send_to_server(action):
    login = entry_login.get()
    password = entry_pass.get()

    if not login or not password:
        messagebox.showwarning("Внимание", "Заполните все поля")
        return

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect(('127.0.0.1', 4000))
            hashed_pw = get_password_hash(password)
            s.send(f"{action}:{login}:{hashed_pw}".encode('utf-8'))
            res = s.recv(1024).decode('utf-8')

            status, msg = res.split(':', 1)
            if status == "SUCCESS":
                messagebox.showinfo("ОК", msg)
                if action == "REG":
                    open_gallery_window(login)
                elif action == "AUTH":
                    show_user_avatar(login)
            else:
                messagebox.showerror("Ошибка", msg)
            clear_fields()
    except Exception as e:
        messagebox.showerror("Ошибка", f"Нет связи с сервером: {e}")



root = tk.Tk()
root.title("Secure Auth")
root.geometry("260x350")

label_avatar = tk.Label(root)
label_avatar.pack(pady=5)

tk.Label(root, text="Логин").pack(pady=5)
entry_login = tk.Entry(root)
entry_login.pack()

tk.Label(root, text="Пароль").pack(pady=5)
entry_pass = tk.Entry(root, show="*")
entry_pass.pack()

tk.Button(root, text="Войти", command=lambda: send_to_server("AUTH"), width=15).pack(pady=10)
tk.Button(root, text="Регистрация", command=lambda: send_to_server("REG"), width=15).pack()

root.mainloop()