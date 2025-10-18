import socket
import threading
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import Canvas, Scrollbar, Frame, Label, Entry, END, BOTH, RIGHT, LEFT, Y
from datetime import datetime
from encryption import encrypt_message, decrypt_message

# -------------------------
# Connection Setup
# -------------------------
HOST = '127.0.0.1'
PORT = 55555

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    client.connect((HOST, PORT))
except Exception as e:
    print("❌ Could not connect to server:", e)
    exit()

# -------------------------
# GUI Setup
# -------------------------
app = ttk.Window(themename="darkly")
app.title("🔒 Secure Chat")
app.geometry("500x600")
app.resizable(False, False)

# Header
header = Frame(app, bg="#2e2e3f", height=50)
header.pack(fill="x")
Label(header, text="🔒 Secure Chat", font=("Segoe UI", 16, "bold"), bg="#2e2e3f", fg="white").pack(side=LEFT, padx=10)
status_label = Label(header, text="Connected", font=("Segoe UI", 10), bg="#2e2e3f", fg="green")
status_label.pack(side=RIGHT, padx=10)

# Chat container
chat_frame = Frame(app, bg="#1e1e2f")
chat_frame.pack(padx=10, pady=(5,0), fill=BOTH, expand=True)

canvas = Canvas(chat_frame, bg="#1e1e2f", highlightthickness=0)
scrollbar = Scrollbar(chat_frame, orient="vertical", command=canvas.yview)
scrollable_frame = Frame(canvas, bg="#1e1e2f")

scrollable_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas.create_window((0,0), window=scrollable_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side=LEFT, fill=BOTH, expand=True)
scrollbar.pack(side=RIGHT, fill=Y)

# Entry and Send button
entry_frame = Frame(app, bg="#1e1e2f")
entry_frame.pack(fill="x", padx=10, pady=10)

message_entry = Entry(entry_frame, font=("Segoe UI", 12), bg="#2e2e3f", fg="white", insertbackground="white")
message_entry.pack(side=LEFT, fill="x", expand=True, ipady=6, padx=(0,10))

send_button = ttk.Button(entry_frame, text="✈", bootstyle="success-outline", width=4)
send_button.pack(side=RIGHT)

# -------------------------
# Functions
# -------------------------
def add_message(text, sender="You"):
    time = datetime.now().strftime("%H:%M")
    bubble_color = "#4a76a8" if sender=="You" else "#3a3a3a"
    anchor = "e" if sender=="You" else "w"

    bubble = Frame(scrollable_frame, bg=bubble_color, padx=10, pady=5)
    Label(bubble, text=text, font=("Segoe UI", 11), fg="white", bg=bubble_color, wraplength=300, justify=LEFT).pack()
    Label(bubble, text=time, font=("Segoe UI", 8), fg="#cccccc", bg=bubble_color, anchor="e").pack(anchor="e")
    bubble.pack(anchor=anchor, pady=5, padx=5)

    canvas.update_idletasks()
    canvas.yview_moveto(1.0)

def receive_messages():
    while True:
        try:
            encrypted = client.recv(1024)
            if not encrypted:
                break
            message = decrypt_message(encrypted)
            add_message(message, sender="Peer")
        except:
            break

def send_message(event=None):
    msg = message_entry.get()
    if msg.strip() == "":
        return
    try:
        encrypted = encrypt_message(msg)
        client.send(encrypted)
        add_message(msg, sender="You")
        message_entry.delete(0, END)
    except Exception as e:
        print("Error sending message:", e)

send_button.config(command=send_message)
app.bind("<Return>", send_message)

threading.Thread(target=receive_messages, daemon=True).start()

app.mainloop()
