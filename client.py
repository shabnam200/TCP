import socket
import threading
import json
import tkinter as tk
from tkinter import simpledialog, messagebox
from datetime import datetime

HOST = '127.0.0.1'
PORT = 65432

class ChatClient:
    def __init__(self, master):
        self.master = master
        self.master.title("ProChat")
        self.master.geometry("600x550")
        self.master.resizable(False, False)

        self.master.withdraw()
        
        self.nickname = simpledialog.askstring("Nickname", "What is your name?")
        if not self.nickname:
            self.master.destroy()
            return
        
        self.master.deiconify()

        self.setup_ui()
        
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.client.connect((HOST, PORT))
            self.client.send(self.nickname.encode('utf-8'))
        except:
            messagebox.showerror("Error", "Server is offline.")
            self.master.destroy()
            return

        threading.Thread(target=self.receive_messages, daemon=True).start()

    def setup_ui(self):
        self.master.grid_columnconfigure(0, weight=1)
        self.master.grid_rowconfigure(0, weight=1)

        # Chat display
        self.chat_canvas = tk.Canvas(self.master, bg="white", highlightthickness=0)
        self.scroll_frame = tk.Frame(self.chat_canvas, bg="white")
        self.scrollbar = tk.Scrollbar(self.master, command=self.chat_canvas.yview)
        
        self.chat_canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw", width=420)
        self.chat_canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.chat_canvas.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.scrollbar.grid(row=0, column=1, sticky="ns")

        # Sidebar
        self.sidebar = tk.Frame(self.master, width=150, bg="#ffffff")
        self.sidebar.grid(row=0, column=2, sticky="ns", padx=5, pady=10)
        tk.Label(self.sidebar, text="Online Users", font=("Arial", 10, "bold"), bg="white").pack(pady=5)
        self.users_list = tk.Listbox(self.sidebar, bd=0, font=("Arial", 9))
        self.users_list.pack(fill="both", expand=True)

        # Input
        self.entry_frame = tk.Frame(self.master, bg="#f0f2f5")
        self.entry_frame.grid(row=1, column=0, columnspan=3, sticky="ew", padx=10, pady=10)
        
        self.entry = tk.Entry(self.entry_frame, font=("Arial", 12))
        self.entry.pack(side="left", fill="x", expand=True, padx=5)
        self.entry.bind("<Return>", lambda e: self.send_chat())

        tk.Button(self.entry_frame, text="Send", bg="#0084ff", fg="white", 
                  command=self.send_chat, width=10).pack(side="right")

    def add_bubble(self, text, sender="other", name="", time_val=""):
        if not time_val:
            time_val = datetime.now().strftime("%I:%M %p")
            
        frame = tk.Frame(self.scroll_frame, bg="white")
        frame.pack(fill="x", pady=2)

        if sender == "system":
            lbl = tk.Label(frame, text=text, fg="gray", bg="white", font=("Arial", 8, "italic"))
            lbl.pack(expand=True)
        else:
            align = "e" if sender == "self" else "w"
            bubble_color = "#0084ff" if sender == "self" else "#e4e6eb"
            text_color = "white" if sender == "self" else "black"
            
            # Container for bubble
            bubble_container = tk.Frame(frame, bg="white")
            bubble_container.pack(anchor=align)

            if sender == "other":
                tk.Label(bubble_container, text=name, font=("Arial", 7, "bold"), bg="white", fg="gray").pack(anchor="w")

            content = f"{text}\n{time_val}"
            bubble = tk.Label(bubble_container, text=content, bg=bubble_color, fg=text_color, 
                              padx=10, pady=5, font=("Arial", 10), wraplength=250, justify="right")
            bubble.pack(anchor=align)

        self.scroll_frame.update_idletasks()
        self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all"))
        self.chat_canvas.yview_moveto(1.0)

    def receive_messages(self):
        while True:
            try:
                raw = self.client.recv(4096).decode('utf-8')
                if not raw: break
                
                lines = raw.strip().split('\n')
                for line in lines:
                    if not line: continue
                    data = json.loads(line)
                    
                    if data["type"] == "chat":
                        self.add_bubble(data["message"], "other", data["sender"], data["timestamp"])
                    elif data["type"] == "system":
                        self.add_bubble(data["message"], "system")
                    elif data["type"] == "user_list":
                        self.users_list.delete(0, tk.END)
                        for u in data["users"]:
                            self.users_list.insert(tk.END, u)
            except:
                break

    def send_chat(self):
        msg = self.entry.get().strip()
        if msg:
            try:
                payload = json.dumps({"type": "chat", "message": msg}) + "\n"
                self.client.send(payload.encode('utf-8'))
                self.add_bubble(msg, "self") # Local display
                self.entry.delete(0, tk.END)
            except:
                pass

if __name__ == "__main__":
    root = tk.Tk()
    ChatClient(root)
    root.mainloop()