import socket

HOST = '127.0.0.1'
PORT = 6000

# Create socket
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# Bind and listen
server.bind((HOST, PORT))
server.listen(5)

print("Server waiting for connection...")

while True:
    conn, addr = server.accept()
    print("Connected to:", addr)

    data = conn.recv(1024).decode()
    print("Client says:", data)

    # Optional: send response back
    conn.send("Message received".encode())

    conn.close()