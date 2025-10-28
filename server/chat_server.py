import socket
import threading
#from cryptography.hazmat.primitives.asymmetric import rsa

class ChatServer:
    def __init__(self, host='localhost', port=12345):
        self.server_address = (host, port)
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.clients = []
        self.usernames = []
        self.running = False
        
    def start(self):
        self.socket.bind(self.server_address)
        self.socket.listen(5)
        print(f"Chat server started on {self.server_address[0]}:{self.server_address[1]}")
        self.running = True
        while self.running:
            client_socket, client_address = self.socket.accept()
            print(f"New connection from {client_address}")
            username = client_socket.recv(1024).decode('utf-8')
            self.usernames.append(username)
            self.add_client(client_socket, username)
            threading.Thread(target=self.handle_client, args=(client_socket,)).start()

    def handle_client(self, client_socket):
        while self.running:
            try:
                message = client_socket.recv(1024).decode('utf-8')
                if message:
                    print(f"Received message: {message}")
                    self.broadcast(message)
            except ConnectionResetError:
                self.remove_client(client_socket, username="")
                break

    def broadcast(self, message):
        for client in self.clients:
            client.sendall(message.encode('utf-8'))

    def terminate(self):
        self.running = False
        self.socket.close()
        for client in self.clients:
            client.close()
        print("Chat session terminated.")

    def add_client(self, client_socket, username):
        self.clients.append(client_socket)
        self.broadcast(f"{username} has joined the chat.")

    def remove_client(self, client_socket, username):
        if client_socket in self.clients:
            try:
                if username in self.usernames:
                    self.clients.remove(client_socket)
                    self.usernames.remove(username)
                    self.broadcast(f"{username} has left the chat.")
            except ValueError:
                pass
        try:
            client_socket.close()
        except OSError:
            pass

if __name__ == "__main__":
    server = ChatServer()
    server.start()