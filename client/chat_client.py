import sys
import os
import threading
import socket

sys.path.insert(0, '../server')
import chat_server

#from cryptography.hazmat.primitives.asymmetric import rsa, padding
#from cryptography.hazmat.primitives import hashes

class ChatClient:
    def __init__(self, host='localhost', port=12345,):
        self.server_address = (host, port)
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.username = ""
        self.private_key = None
        self.public_key = None
        self.running = True

    def connect(self):
        try:
            while not self.username:
                self.username = input("Enter your username: ").strip()

            self.socket.connect(self.server_address)
            self.socket.send(self.username.encode('utf-8'))
            print(f"Connected to chat server at {self.server_address[0]}:{self.server_address[1]} as {self.username}")
            print("Type your messages below. Type '/quit' to exit.")
        except ConnectionRefusedError:
            print("Failed to connect to the server.")
            self.running = False

    #def generate_keys(self):
    #    self.private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    #    self.public_key = self.private_key.public_key()        

    #def encrypt_message(self, message):
    #    ciphertext = self.public_key.encrypt(
    #        message.encode('utf-8'),
    #        padding.OAEP(
    #            mgf=padding.MGF1(algorithm=hashes.SHA256()),
    #            algorithm=hashes.SHA256(),
    #        )
    #    )
    #    return ciphertext 
    
    def send_message(self, message):
        full_message = f"{self.username}: {message}"
        try:
            self.socket.sendall(full_message.encode('utf-8'))
        except BrokenPipeError:
            print("Failed to send message. Connection to server lost.")
            self.running = False

    def receive_messages(self):
        while self.running:
            try:
                message = self.socket.recv(1024).decode('utf-8')
                if message:
                    print(message)
                else:
                    print("Disconnected from server.")
                    self.running = False
            except ConnectionResetError:
                print("Connection to server lost.")
                self.running = False

if __name__ == "__main__":
    client = ChatClient()
    client.connect()

    if client.running:
        threading.Thread(target=client.receive_messages, daemon=True).start()

        try:
            while client.running:
                message = input(">> ")
                if message.lower() == '/quit':
                    chat_server.ChatServer.remove_client(client.socket, client.username)
                else:
                    client.send_message(message)
        except KeyboardInterrupt:
            chat_server.ChatServer.remove_client(client.socket, client.username)