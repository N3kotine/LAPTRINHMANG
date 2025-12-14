from datetime import datetime
from tkinter import (
    Tk,
    Listbox,
    Button,
    Entry,
    END,
    Scrollbar,
    SINGLE,
    Label,
    filedialog,
    Toplevel,
    Text,
    Checkbutton,
    BooleanVar,
    messagebox,
)
import tkinter.font as font
import socket
import threading
import base64
import os
from database import (
    initialize_database,
    seed_menu,
    save_order,
    fetch_menu_items,
    fetch_recent_orders,
    update_menu_availability,
    clear_order_history,
)

# Function to send message to client
def send_message():
    message = input.get()
    selected_index = lst_clients.curselection()  # Get the index of the selected client
    if selected_index:  # Check if any client is selected
        client_socket = client_sockets[selected_index[0]]  # Get the selected client socket
        client_socket.sendall(message.encode())
        lstms.insert(END, "You to máy {}: {}".format(client_sockets.index(client_socket) + 1, message))
    else:
        lstms.insert(END, "You: " + message)
        for client_socket in client_sockets:
            client_socket.sendall(message.encode())
    input.delete(0, END)
# Danh sách lưu giá tiền của mỗi món hàng đã chọn

def update_clients_list():
    lst_clients.delete(0, END)
    for client_socket in client_sockets:
        # lst_clients.insert(END, client_socket.getpeername()[0])
        client_address = client_socket.getpeername()
        client_info = f"{client_address[0]}:{client_address[1]}"
        lst_clients.insert(END, client_info)
    print(client_sockets)

def receive_messages(client_socket, address):
    while True:
        try:
            message = client_socket.recv(65536).decode()
            # Khởi tạo từ điển để lưu trữ số lượng của mỗi mặt hàng
            item_quantity = {}
            total_price = 0
            print(message)
            # print(message)
            if "***" in message:
                lstms.insert(END,"Máy {}: {}".format(client_sockets.index(client_socket) + 1, message.replace("***", "")))
            else:
                orders = message.split('\n')
                lst.insert(END, "Máy {}: Order \t\t\t\t\t{}".format(client_sockets.index(client_socket) + 1,str(datetime.now())))

                order_details = {}

                for order in orders:
                    # Tách tên mặt hàng và giá
                    item_name, price_str = order.split("Giá: ")
                    print(item_name)
                    price = int(price_str.split(" VND")[0])
                    print(price)

                    # Tăng số lượng tương ứng của mặt hàng trong từ điển
                    if item_name in item_quantity:
                        # Nếu đã tồn tại, tăng số lượng
                        item_quantity[item_name] += 1
                    else:
                        # Nếu chưa tồn tại, thêm mặt hàng mới vào từ điển với số lượng là 1
                        item_quantity[item_name] = 1

                    code = None
                    display_name = str(item_name).replace("order", "").strip()
                    if "." in display_name:
                        potential = display_name.split(".", 1)
                        if potential[0].isdigit():
                            code = potential[0]
                            display_name = potential[1].strip()

                    if display_name in order_details:
                        order_details[display_name]["quantity"] += 1
                    else:
                        order_details[display_name] = {
                            "code": code,
                            "name": display_name,
                            "quantity": 1,
                            "price": price,
                        }

                    # Hiển thị mặt hàng và giá trị
                    # lst.insert(END, order)
                    total_price += price
                #hiển thị số loại vật phẩm
                num_unique_items = len(set(item_quantity))
                lst.insert(END, f"Máy {client_sockets.index(client_socket) + 1} đã yêu cầu đơn hàng gồm {num_unique_items} loại vật phẩm:")
                # Hiển thị số lượng của các mặt hàng
                for item_name, quantity in item_quantity.items():

                    item_name = str(item_name).replace("order","")
                    lst.insert(END, f"{item_name}: {quantity} đơn")

                lst.insert(END, f"Total bill: {total_price} VND")
                lst.insert(END, "\r\n")

                try:
                    save_order(
                        client_socket.getpeername(),
                        order_details.values(),
                        total_price,
                    )
                except Exception as exc:
                    lst.insert(END, f"Lỗi lưu lịch sử order: {exc}")
        except ConnectionResetError:
            print("Connection reset by peer")
            client_sockets.remove(client_socket)
            update_clients_list()
            break
        except:
            print("An error occurred!")
            break


def send_qr_image():
    if not client_sockets:
        lstms.insert(END, "Chưa có client nào kết nối để gửi QR.")
        return

    file_path = filedialog.askopenfilename(
        title="Chọn ảnh QR thanh toán",
        filetypes=[
            ("Image Files", "*.png;*.jpg;*.jpeg;*.gif"),
            ("All Files", "*.*"),
        ],
    )
    if not file_path:
        lstms.insert(END, "Đã hủy gửi QR.")
        return

    try:
        with open(file_path, "rb") as image_file:
            encoded_data = base64.b64encode(image_file.read()).decode("utf-8")
    except (OSError, ValueError) as exc:
        lstms.insert(END, f"Lỗi đọc ảnh QR: {exc}")
        return

    file_name = os.path.basename(file_path)
    payload = f"IMG:{file_name}:{encoded_data}"

    selected_index = lst_clients.curselection()
    targets = (
        [client_sockets[selected_index[0]]] if selected_index else client_sockets[:]
    )

    for sock in targets:
        try:
            sock.sendall(payload.encode())
        except OSError as exc:
            lstms.insert(
                END,
                f"Lỗi gửi QR tới máy {client_sockets.index(sock) + 1}: {exc}",
            )

    recipient_text = (
        f"máy {client_sockets.index(targets[0]) + 1}"
        if len(targets) == 1
        else f"{len(targets)} client"
    )
    lstms.insert(END, f"Đã gửi ảnh QR {file_name} tới {recipient_text}.")


def show_database_data():
    menu_items = fetch_menu_items()
    recent_orders = fetch_recent_orders()

    db_window = Toplevel(win)
    db_window.title("Dữ liệu Menu & Lịch sử Order")
    text = Text(db_window, width=110, height=30)
    text.pack(padx=12, pady=12)

    text.insert(END, "=== MENU HIỆN TẠI ===\n")
    if menu_items:
        for item in menu_items:
            text.insert(
                END,
                f"- Mã {item.get('code')}: {item.get('name')} ({item.get('price')} VND) "
                f"- {'Còn' if item.get('available') else 'Hết'}\n",
            )
    else:
        text.insert(END, "Chưa có dữ liệu menu.\n")

    text.insert(END, "\n=== LỊCH SỬ ORDER GẦN ĐÂY ===\n")
    if recent_orders:
        for entry in recent_orders:
            order = entry["order"]
            text.insert(
                END,
                f"\nĐơn #{order['id']} - {order['created_at']} - "
                f"Client: {order['client_ip']}:{order['client_port']} - "
                f"Tổng: {order['total_price']} VND\n",
            )
            for item in entry["items"]:
                text.insert(
                    END,
                    f"    • {item['item_name']} x{item['quantity']} ({item['price']} VND)\n",
                )
    else:
        text.insert(END, "Chưa có đơn hàng nào.\n")

    text.config(state="disabled")


def broadcast_menu_status(target_socket=None):
    menu_items = fetch_menu_items()
    sockets = [target_socket] if target_socket else client_sockets[:]
    for sock in sockets:
        if not sock:
            continue
        for item in menu_items:
            try:
                sock.sendall(
                    f"MENU_AVAIL:{item['code']}:{1 if item.get('available') else 0}\n".encode()
                )
            except OSError:
                continue


def open_menu_manager():
    menu_items = fetch_menu_items()
    if not menu_items:
        messagebox.showinfo("Thông báo", "Chưa có dữ liệu menu trong cơ sở dữ liệu.")
        return

    manager_window = Toplevel(win)
    manager_window.title("Quản lý menu")

    vars_by_code = {}

    for idx, item in enumerate(menu_items):
        var = BooleanVar(value=bool(item.get("available")))
        vars_by_code[item["code"]] = var
        Checkbutton(
            manager_window,
            text=f"{item['code']}. {item['name']} ({item['price']} VND)",
            variable=var,
        ).grid(row=idx, column=0, sticky="w", padx=10, pady=4)

    def save_changes():
        for code, var in vars_by_code.items():
            update_menu_availability(code, var.get())
        lstms.insert(END, "Đã cập nhật trạng thái menu.")
        broadcast_menu_status()
        manager_window.destroy()

    Button(
        manager_window,
        text="Lưu thay đổi",
        command=save_changes,
        background="#4caf50",
        fg="white",
        width=15,
    ).grid(row=len(menu_items), column=0, pady=10)


def clear_history():
    if not messagebox.askyesno(
        "Xác nhận", "Bạn có chắc muốn xóa toàn bộ lịch sử đơn hàng?"
    ):
        return
    clear_order_history()
    lst.insert(END, "Đã xóa toàn bộ lịch sử đơn hàng.")

# Function to handle client connections
def handle_connections(server_socket):
    while True:
        server_socket.listen()
        connect, adr = server_socket.accept()
        client_sockets.append(connect)
        update_clients_list()
        broadcast_menu_status(connect)
        threading.Thread(target=receive_messages, args=(connect, adr)).start()

# Function to initialize socket connection
def connect_to_server():
    global server_socket
    serverIP = '127.0.0.10'  # Change this to your server IP address
    severPort = 10000        # Change this to your server port
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind((serverIP, severPort))
    threading.Thread(target=handle_connections, args=(server_socket,)).start()

client_sockets = []
MENU_ITEMS = [
    {"code": "1", "name": "Mỳ Tôm Trứng", "price": 15000, "image": "noodle.png"},
    {"code": "2", "name": "Coca Cola Japan", "price": 25000, "image": "coca.png"},
    {"code": "3", "name": "Bánh mỳ Đan Mạch", "price": 25000, "image": "bread.png"},
    {"code": "4", "name": "Bò Húc", "price": 15000, "image": "redbull.png"},
    {"code": "5", "name": "Snack Khoai Tây", "price": 10000, "image": "snack.png"},
    {"code": "6", "name": "Cơm rang", "price": 35000, "image": "comRang.png"},
    {"code": "7", "name": "Bún Bò", "price": 30000, "image": "bunBo.png"},
    {"code": "8", "name": "Pepsi", "price": 15000, "image": "pepsi.png"},
    {"code": "9", "name": "Coffee", "price": 20000, "image": "coffee.png"},
    {"code": "10", "name": "Nước Cam", "price": 20000, "image": "orange.png"},
]
def handle_exit():
    # Đóng kết nối với máy chủ trước khi thoát
    if server_socket:
        server_socket.close()
    win.destroy()
    win.quit()
# Tkinter GUI setup
win = Tk()
win.title("Ứng Dụng Order Đồ Ăn Trong Quán Net")
win.minsize(height=500, width=980)

#order
lst = Listbox(win, width=80, height=23)
lst.grid(row=1, column=0)
scrollbar = Scrollbar(win, orient='vertical', command=lst.yview)
scrollbar.grid(row=1, column=1, sticky='ns')
lst.config(yscrollcommand=scrollbar.set)

#tin nhan
lstms = Listbox(win, width=50, height=23)
lstms.grid(row=1, column=2)
scrollbar1 = Scrollbar(win, orient='vertical', command=lstms.yview)
scrollbar1.grid(row=1, column=3, sticky='ns')
lstms.config(yscrollcommand=scrollbar1.set)

lstmslb = Label(win, text = "Tin nhan gui tu client")
lstmslb.grid(row=2, column=2)

lst_clients = Listbox(win, width=25, height=23, selectmode=SINGLE)
lst_clients.grid(row=1, column=4)

input = Entry(win, width=38, font='Arial')
input.grid(row=2, column=0)

btnSend = Button(win, width=15, height=2, text="Gui tin nhan", background="#8ddad5",fg='white', command=send_message)
btnSend.grid(row=3, column=0)

btnSendQR = Button(
    win,
    width=15,
    height=2,
    text="Gửi QR thanh toán",
    background="#f4a460",
    fg="white",
    command=send_qr_image,
)
btnSendQR.grid(row=3, column=2)

btnViewData = Button(
    win,
    width=15,
    height=2,
    text="Xem dữ liệu",
    background="#6c92f5",
    fg="white",
    command=show_database_data,
)
btnViewData.grid(row=3, column=3, padx=5)

btnManageMenu = Button(
    win,
    width=15,
    height=2,
    text="Quản lý menu",
    background="#9c27b0",
    fg="white",
    command=open_menu_manager,
)
btnManageMenu.grid(row=3, column=4, padx=5)

btnClearHistory = Button(
    win,
    width=15,
    height=2,
    text="Xóa lịch sử",
    background="#d32f2f",
    fg="white",
    command=clear_history,
)
btnClearHistory.grid(row=3, column=5, padx=5)

initialize_database()
seed_menu(MENU_ITEMS)
connect_to_server()
# Thêm chức năng xử lý khi đóng cửa sổ
win.protocol("WM_DELETE_WINDOW", handle_exit)
win.mainloop()

