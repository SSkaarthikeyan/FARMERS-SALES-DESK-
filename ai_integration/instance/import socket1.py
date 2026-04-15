import socket

HOST = '127.0.0.1'
PORT = 12345

client = socket.socket()
client.connect((HOST, PORT))

client.send("Hello Server".encode())

data = client.recv(1024).decode()
print("Server says:", data)

client.close()
