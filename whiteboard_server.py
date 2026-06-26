import socket
import threading
import sys

PORT = 8080
MAX_CLIENTS = 2

clients = []
clients_lock = threading.Lock()

def broadcast_to_others(message, sender_conn):
    """Send message to all clients except the sender"""
    with clients_lock:
        for client in clients:
            if client != sender_conn:
                try:
                    client.send(message)
                except:
                    pass

def handle_client(conn, addr):
    """Handle individual client connection"""
    print(f"Client {addr} connected")
    
    try:
        while True:
            data = conn.recv(4096)
            if not data:
                break
            
            print(f"Received from {addr}: {data.decode()[:50]}...")
            
            # Broadcast drawing data to other clients
            broadcast_to_others(data, conn)
    
    except Exception as e:
        print(f"Error with client {addr}: {e}")
    
    finally:
        print(f"Client {addr} disconnected")
        with clients_lock:
            if conn in clients:
                clients.remove(conn)
        conn.close()

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server.bind(('0.0.0.0', PORT))
        server.listen(MAX_CLIENTS)
        print(f"Whiteboard server listening on port {PORT}")
        print(f"Waiting for up to {MAX_CLIENTS} clients to connect...")
        
        while True:
            conn, addr = server.accept()
            
            with clients_lock:
                if len(clients) >= MAX_CLIENTS:
                    print(f"Max clients reached, rejecting {addr}")
                    conn.close()
                    continue
                clients.append(conn)
            
            # Handle client in a new thread
            client_thread = threading.Thread(target=handle_client, args=(conn, addr))
            client_thread.daemon = True
            client_thread.start()
    
    except KeyboardInterrupt:
        print("\nShutting down server...")
    finally:
        server.close()

if __name__ == "__main__":
    main()
