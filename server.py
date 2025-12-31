import socket
import threading
import json
from datetime import datetime

HOST = '127.0.0.1'
PORT = 65432
clients = {}

def broadcast(payload, sender_socket=None):
    
    if "timestamp" not in payload:
        payload["timestamp"] = datetime.now().strftime("%I:%M %p")
    
    data = (json.dumps(payload) + "\n").encode('utf-8')
    for client_socket in list(clients.keys()):
        if client_socket != sender_socket:
            try:
                client_socket.send(data)
            except:
                remove_client(client_socket)

def update_users():
    nicknames_list = list(clients.values())
    broadcast({"type": "user_list", "users": nicknames_list})

def remove_client(client_socket):
    if client_socket in clients:
        nick = clients[client_socket]
        del clients[client_socket]
        client_socket.close()
        print(f"[DISCONNECT] {nick} left.")
        broadcast({"type": "system", "message": f"{nick} left the chat."})
        update_users()

def handle_client(client_socket):
    while True:
        try:
            raw_data = client_socket.recv(4096).decode('utf-8')
            if not raw_data: break
            
           
            messages = raw_data.strip().split('\n')
            for msg in messages:
                if not msg: continue
                data = json.loads(msg)
                
                if data.get("type") == "chat":
                    broadcast({
                        "type": "chat",
                        "sender": clients[client_socket],
                        "message": data["message"]
                    }, sender_socket=client_socket)
        except:
            break
    remove_client(client_socket)

def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[SERVER] Running on {HOST}:{PORT}")

    while True:
        conn, addr = server.accept()
        try:
            nick = conn.recv(1024).decode('utf-8')
            clients[conn] = nick
            print(f"[CONNECT] {nick} joined.")
            broadcast({"type": "system", "message": f"{nick} joined the chat!"})
            update_users()
            threading.Thread(target=handle_client, args=(conn,), daemon=True).start()
        except:
            conn.close()

if __name__ == "__main__":
    start_server()