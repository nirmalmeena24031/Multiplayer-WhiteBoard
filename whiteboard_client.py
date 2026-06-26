import socket
import threading
import tkinter as tk
from tkinter import colorchooser
import sys

PORT = 8080

class WhiteboardClient:
    def __init__(self, server_ip='127.0.0.1'):
        self.server_ip = server_ip
        self.sock = None
        self.running = True
        
        # Create main window
        self.root = tk.Tk()
        self.root.title("Multiplayer Whiteboard")
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Drawing settings
        self.current_color = "black"
        self.brush_size = 2
        
        # Create UI
        self.create_ui()
        
        # Drawing state
        self.last_x = None
        self.last_y = None
        
        # Connect to server
        self.connect_to_server()
        
        # Start receive thread
        self.recv_thread = threading.Thread(target=self.receive_data, daemon=True)
        self.recv_thread.start()
    
    def create_ui(self):
        # Toolbar frame
        toolbar = tk.Frame(self.root, bg='lightgray')
        toolbar.pack(side=tk.TOP, fill=tk.X)
        
        # Color button
        color_btn = tk.Button(toolbar, text="Color", command=self.choose_color)
        color_btn.pack(side=tk.LEFT, padx=5, pady=5)
        
        # Brush size
        tk.Label(toolbar, text="Brush Size:", bg='lightgray').pack(side=tk.LEFT, padx=5)
        self.size_var = tk.IntVar(value=2)
        size_scale = tk.Scale(toolbar, from_=1, to=10, orient=tk.HORIZONTAL, 
                            variable=self.size_var, command=self.change_size)
        size_scale.pack(side=tk.LEFT, padx=5)
        
        # Clear button
        clear_btn = tk.Button(toolbar, text="Clear", command=self.clear_canvas)
        clear_btn.pack(side=tk.LEFT, padx=5)
        
        # Canvas
        self.canvas = tk.Canvas(self.root, bg='white', width=800, height=600)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Bind mouse events
        self.canvas.bind("<Button-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)
    
    def choose_color(self):
        color = colorchooser.askcolor(title="Choose color")[1]
        if color:
            self.current_color = color
    
    def change_size(self, value):
        self.brush_size = int(value)
    
    def clear_canvas(self):
        self.canvas.delete("all")
        # Send clear command to other clients
        self.send_data("CLEAR")
    
    def connect_to_server(self):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((self.server_ip, PORT))
            print(f"Connected to server at {self.server_ip}:{PORT}")
        except Exception as e:
            print(f"Connection failed: {e}")
            sys.exit(1)
    
    def send_data(self, data):
        try:
            self.sock.send(data.encode())
        except Exception as e:
            print(f"Send error: {e}")
    
    def receive_data(self):
        """Receive drawing data from server and draw on canvas"""
        buffer = ""
        while self.running:
            try:
                data = self.sock.recv(4096).decode()
                if not data:
                    print("Disconnected from server")
                    break
                
                buffer += data
                
                # Process complete messages (separated by newlines)
                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)
                    self.process_message(line)
            
            except Exception as e:
                print(f"Receive error: {e}")
                break
    
    def process_message(self, message):
        """Process received drawing message"""
        if message == "CLEAR":
            self.canvas.delete("all")
            return
        
        try:
            parts = message.split(',')
            if len(parts) == 6:
                x1, y1, x2, y2, color, size = parts
                x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                size = int(size)
                
                # Draw line on canvas
                self.canvas.create_line(x1, y1, x2, y2, 
                                      fill=color, 
                                      width=size, 
                                      capstyle=tk.ROUND, 
                                      smooth=True)
        except Exception as e:
            print(f"Error processing message: {e}")
    
    def on_mouse_down(self, event):
        self.last_x = event.x
        self.last_y = event.y
    
    def on_mouse_drag(self, event):
        if self.last_x is not None and self.last_y is not None:
            # Draw locally
            self.canvas.create_line(self.last_x, self.last_y, event.x, event.y,
                                  fill=self.current_color,
                                  width=self.brush_size,
                                  capstyle=tk.ROUND,
                                  smooth=True)
            
            # Send to server
            message = f"{self.last_x},{self.last_y},{event.x},{event.y},{self.current_color},{self.brush_size}\n"
            self.send_data(message)
            
            self.last_x = event.x
            self.last_y = event.y
    
    def on_mouse_up(self, event):
        self.last_x = None
        self.last_y = None
    
    def on_closing(self):
        self.running = False
        if self.sock:
            self.sock.close()
        self.root.destroy()
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    server_ip = '127.0.0.1'
    
    if len(sys.argv) > 1:
        server_ip = sys.argv[1]
    
    client = WhiteboardClient(server_ip)
    client.run()
