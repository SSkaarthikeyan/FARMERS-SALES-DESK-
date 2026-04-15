import socket

HOST = '127.0.0.1'
PORT = 12345

server = socket.socket()
server.bind((HOST, PORT))
server.listen(1)

print("Server waiting for connection...")

conn, addr = server.accept()
print("Connected to:", addr)

data = conn.recv(1024).decode()
print("Client says:", data)

conn.send("Hello from Server".encode())

conn.close()
server.close()
