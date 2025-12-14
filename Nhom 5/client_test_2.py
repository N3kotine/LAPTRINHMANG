from tkinter import *
import socket
import threading
from time import sleep
from tkinter import messagebox
import base64
import os
import binascii
from tkinter import TclError

MENU_ITEMS = [
    {
        "code": "1",
        "name": "Mỳ Tôm Trứng",
        "price": 15000,
        "display_text": "1.Mỳ Tôm Trứng \nGiá: 15000 VND\n",
        "order_text": "1.Mỳ Tôm Trứng Giá: 15000 VND ",
        "image": "noodle.png",
        "column": 0,
    },
    {
        "code": "2",
        "name": "Coca Cola Japan",
        "price": 25000,
        "display_text": "2.Coca Cola Japan \nGiá: 25000 VND\n",
        "order_text": "2.Coca Cola Japan Giá: 25000 VND ",
        "image": "coca.png",
        "column": 0,
    },
    {
        "code": "3",
        "name": "Bánh mỳ Đan Mạch",
        "price": 25000,
        "display_text": "3.Bánh mỳ Đan Mạch \nGiá: 25000 VND\n",
        "order_text": "3.Bánh mỳ Đan Mạch Giá: 25000 VND ",
        "image": "bread.png",
        "column": 0,
    },
    {
        "code": "4",
        "name": "Bò Húc",
        "price": 15000,
        "display_text": "4.Bò Húc \nGiá: 15000 VND\n",
        "order_text": "4.Bò Húc Giá: 15000 VND ",
        "image": "redbull.png",
        "column": 0,
    },
    {
        "code": "5",
        "name": "Snack Khoai Tây",
        "price": 10000,
        "display_text": "5.Snack Khoai Tây \nGiá: 10000 VND\n",
        "order_text": "5.Snack Khoai Tây Giá: 10000 VND ",
        "image": "snack.png",
        "column": 0,
    },
    {
        "code": "6",
        "name": "Cơm rang",
        "price": 35000,
        "display_text": "6.Cơm rang \nGiá: 35000 VND\n",
        "order_text": "6.Cơm rang Giá: 35000 VND ",
        "image": "comRang.png",
        "column": 1,
    },
    {
        "code": "7",
        "name": "Bún Bò",
        "price": 30000,
        "display_text": "7.Bún Bò \nGiá: 30000 VND\n",
        "order_text": "7.Bún Bò Giá: 30000 VND ",
        "image": "bunBo.png",
        "column": 1,
    },
    {
        "code": "8",
        "name": "Pepsi",
        "price": 15000,
        "display_text": "8.Pepsi\nGiá: 15000 VND\n",
        "order_text": "8.Pepsi Giá: 15000 VND ",
        "image": "pepsi.png",
        "column": 1,
    },
    {
        "code": "9",
        "name": "Coffee",
        "price": 20000,
        "display_text": "9.Coffee\nGiá: 20000 VND\n",
        "order_text": "9.Coffee Giá: 20000 VND ",
        "image": "coffee.png",
        "column": 1,
    },
    {
        "code": "10",
        "name": "Nước Cam",
        "price": 20000,
        "display_text": "10.Nước Cam\nGiá: 20000 VND\n",
        "order_text": "10.Nước Cam Giá: 20000 VND ",
        "image": "orange.png",
        "column": 1,
    },
]

menu_widgets = {}
menu_photos = {}

def receive_messages():
    while True:
        try:
            raw_message = client_socket.recv(65536).decode()
            if not raw_message:
                lst.insert(END, "Server: Kết nối đã đóng.")
                break
            segments = raw_message.splitlines() or [raw_message]
            for message in segments:
                if not message:
                    continue
                if message.startswith("IMG:"):
                    try:
                        _, file_name, encoded = message.split(":", 2)
                    except ValueError:
                        lst.insert(END, "Chủ Quán: Đã nhận dữ liệu ảnh không hợp lệ.")
                        continue
                    win.after(
                        0,
                        lambda fn=file_name, data=encoded: handle_qr_image(fn, data),
                    )
                elif message.startswith("MENU_AVAIL:"):
                    try:
                        _, code, status = message.split(":", 2)
                        available = status == "1"
                    except ValueError:
                        continue
                    win.after(
                        0, lambda c=code, a=available: update_menu_visibility(c, a)
                    )
                else:
                    lst.insert(END, "Chủ Quán: " + message)
        except (ConnectionResetError, ConnectionAbortedError):
            lst.insert(END, "Server: Kết nối đã đóng.")
            break
        except OSError as exc:
            lst.insert(END, f"Lỗi kết nối: {exc}")
            break

def update_total_price():
    # Tính lại tổng tiền dựa trên giá của từng món hàng và số lượng
    total_price = sum(item_prices)
    # tổng tiền
    return total_price


def update_bill_list():
    bill_list.delete(0, END)
    # Thêm mỗi món hàng và số lượng vào danh sách hiển thị
    for item, quantity in selected_itemsx.items():
        bill_list.insert(END, f"{item} x{quantity}")

selected_itemsx = {}
# lst_order1 = []
def creOrder(menu_item):
    message = menu_item["order_text"]
    price = menu_item["price"]
    item_name = str(message)
    selected_items.append(message)
    # Kiểm tra xem món hàng đã tồn tại trong danh sách chưa
    if item_name in selected_itemsx:
        # Nếu đã tồn tại, tăng số lượng lên 1
        selected_itemsx[item_name] += 1
    else:
        # Nếu chưa tồn tại, thêm món hàng vào danh sách với số lượng là 1
        selected_itemsx[item_name] = 1
    # Lưu giá của món hàng đã chọn vào danh sách
    item_prices.append(price)
    lst_order.append(item_name)
    #update bill order hien thi len lst2
    update_bill_list()
    money = update_total_price()
    tongTien.config(text=f'Total: {money} ')
    print("gia",item_prices)
    print("lst order",lst_order)
    print("dic hang hoa",selected_itemsx)

def connect_to_server():
    global client_socket
    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_address = ('127.0.0.10', 10000)   #chinh sua ip de ke noi trong lan
        client_socket.connect(server_address)
        threading.Thread(target=receive_messages).start()
    except:
        print("không kết nối được máy chủ")

def send_message():
    message3 = entry.get()
    lst.insert(END, "You: " + message3)
    entry.delete(0, END)
    if client_socket:
        try:
            client_socket.send(("***"+ message3).encode())
            print("Da gui tin nhan")
        except OSError:
            lst.insert(END, "Kết nối đã đóng, không thể gửi tin nhắn.")

def send_order_to_server():
    if client_socket:
        try:
            check = messagebox.askyesno("Xác nhận","Bạn chắc chắn muốn gửi?")
            if(check == True):
                # Chuyển danh sách selected_items thành chuỗi
                order_message = "\n".join(selected_items)

                # lstorder = bill_order(lst_order)
                print(order_message)
                money = update_total_price()
                # Tính số loại vật phẩm đã order, không tính vật phẩm trùng
                num_unique_items = len(set(selected_itemsx))
                lst.insert(END, f"Bạn đã yêu cầu đơn hàng gồm {num_unique_items} loại vật phẩm:")
                for item, quantity in selected_itemsx.items():
                    lst.insert(END, f"{item} x{quantity} đơn")

                lst.insert(END, f"Tổng bill: {money}")
                # Gửi chuỗi đến server
                client_socket.send(order_message.encode())
                lst.insert(END, "đến máy chủ.")
                # Clear the order lists after sending
                selected_items.clear()
                selected_itemsx.clear()
                lst_order.clear()
                # lst_order1.clear()
                item_prices.clear()
                bill_list.delete(0, END)
            else:
                messagebox.showinfo("Thông báo","Chưa được gửi!")
        except OSError:
            lst.insert(END, "Kết nối đã đóng, không thể gửi đơn hàng.")


def delete_items():
    selection = bill_list.curselection()
    if not selection:
        messagebox.showinfo("Thông báo", "Vui lòng chọn món trong danh sách để xóa.")
        return

    selected_text = bill_list.get(selection[0])
    try:
        item_name = selected_text.rsplit(" x", 1)[0]
    except ValueError:
        messagebox.showerror("Lỗi", "Không thể xác định món hàng được chọn.")
        return

    quantity = selected_itemsx.get(item_name, 0)
    if quantity <= 0:
        messagebox.showerror("Lỗi", "Món đã chọn không còn trong danh sách.")
        return

    try:
        price = int(item_name.split("Giá: ")[1].split(" VND")[0])
    except (IndexError, ValueError):
        price = None

    removed_count = 0
    while removed_count < quantity:
        try:
            idx = selected_items.index(item_name)
        except ValueError:
            break
        selected_items.pop(idx)
        if idx < len(item_prices):
            item_prices.pop(idx)
        elif price is not None:
            try:
                item_prices.remove(price)
            except ValueError:
                pass
        removed_count += 1

    selected_itemsx.pop(item_name, None)
    update_bill_list()
    bill_list.selection_clear(0, END)

    money = update_total_price()
    tongTien.config(text=f'Total: {money} ')


def handle_exit():
    # Đóng kết nối với máy chủ trước khi thoát
    if client_socket:
        client_socket.close()
    win.destroy()
    win.quit()


RECEIVED_QR_DIR = os.path.join(os.path.dirname(__file__), "received_qr")
_qr_image_refs = []


def handle_qr_image(file_name: str, encoded_data: str):
    os.makedirs(RECEIVED_QR_DIR, exist_ok=True)
    file_path = os.path.join(RECEIVED_QR_DIR, file_name)

    try:
        with open(file_path, "wb") as image_file:
            image_file.write(base64.b64decode(encoded_data))
    except (OSError, ValueError, binascii.Error) as exc:
        lst.insert(END, f"Lỗi lưu ảnh QR: {exc}")
        return

    def _show_image():
        qr_window = Toplevel(win)
        qr_window.title("QR Thanh Toán")
        try:
            qr_photo = PhotoImage(file=file_path)
        except TclError:
            qr_window.destroy()
            try:
                if hasattr(os, "startfile"):
                    os.startfile(file_path)
                    lst.insert(
                        END,
                        f"Chủ Quán: Đã gửi QR {file_name}. Mở bằng ứng dụng mặc định.",
                    )
                else:
                    messagebox.showinfo(
                        "QR Thanh toán",
                        f"Ảnh QR đã lưu tại: {file_path}",
                    )
            except OSError as exc:
                messagebox.showerror(
                    "QR Thanh toán", f"Không thể mở ảnh QR. Đường dẫn: {file_path}\n{exc}"
                )
            return

        qr_label = Label(qr_window, image=qr_photo)
        qr_label.pack(padx=12, pady=12)
        _qr_image_refs.append(qr_photo)

    lst.insert(END, f"Chủ Quán: Đã gửi QR {file_name}.")
    _show_image()


def update_menu_visibility(code: str, available: bool):
    info = menu_widgets.get(code)
    if not info:
        return
    if available:
        if info["hidden"]:
            info["button"].grid(row=info["row_button"], column=info["column"])
            info["label"].grid(row=info["row_label"], column=info["column"])
            info["hidden"] = False
        info["button"].config(state=NORMAL)
    else:
        if not info["hidden"]:
            info["button"].grid_remove()
            info["label"].grid_remove()
            info["hidden"] = True
        info["button"].config(state=DISABLED)


win = Tk()
win.title("Máy số 1")
win.minsize(height=400, width=700)

lst = Listbox(win, width=70, height=10)
lst.place(x=250, y=0)

entry = Entry(win, width=38, font='Arial')
entry.place(x=250, y=180)

btn_send_message = Button(
    win, width=16, height=2, text="Gửi Tin Nhắn", bg="#8ddad5", fg='white'
)
btn_send_order = Button(
    win, width=16, height=2, text="Send Order", bg="#8ddad5", fg='white', command=send_order_to_server
)
btn_delete_order = Button(
    win,
    width=16,
    height=2,
    text="Xóa Danh Sách Order",
    bg="#8ddad5",
    fg='white',
    command=delete_items,
)

btn_send_message.place(x=340, y=230)
btn_send_order.place(x=250, y=550)
btn_delete_order.place(x=440, y=550)

btn_send_message.config(command=send_message)

# Danh sách lưu giá tiền của mỗi món hàng đã chọn
item_prices = []
# Danh sách lưu món hàng đã chọn
selected_items = []
lst_order = []
# Tạo listbox để hiển thị danh sách tính tiền
bill_list = Listbox(win, width=70, height=10)
bill_list.place(x=250, y=300)

column_rows = {0: 2, 1: 2}

for item in MENU_ITEMS:
    photo = PhotoImage(file=item["image"])
    menu_photos[item["code"]] = photo

    row_button = column_rows[item["column"]] - 1
    row_label = column_rows[item["column"]]

    button = Button(
        win,
        image=photo,
        command=lambda menu_item=item: creOrder(menu_item),
    )
    label = Label(win, text=item["display_text"])

    button.grid(row=row_button, column=item["column"])
    label.grid(row=row_label, column=item["column"])

    menu_widgets[item["code"]] = {
        "button": button,
        "label": label,
        "row_button": row_button,
        "row_label": row_label,
        "column": item["column"],
        "hidden": False,
    }

    column_rows[item["column"]] += 2

# Tạo label để hiển thị tổng tiền
tongTien = Label(win, fg='red', text=f'Total: 0 ', width=10, height=1)
tongTien.place(x=250, y=490)
# Kết nối đến máy chủ
connect_to_server()
# Thêm chức năng xử lý khi đóng cửa sổ
win.protocol("WM_DELETE_WINDOW", handle_exit)
# Khởi chạy vòng lặp chính của ứng dụng
win.mainloop()

