# Multiplayer Whiteboard

A real-time collaborative whiteboard that lets two users draw together over a local network. Built with Python using sockets for networking and Tkinter for the GUI.

![Python](https://img.shields.io/badge/python-3.x-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

## Features

- Real-time drawing synchronized between two connected clients
- Adjustable brush size (1–10)
- Full color picker
- Shared canvas clear command (synced across all clients)
- Lightweight — no external dependencies beyond the Python standard library

## Requirements

- Python 3.x
- Tkinter (usually included with Python; on Linux you may need `sudo apt install python3-tk`)

## Getting Started

### 1. Start the server

Run the server on the machine that will host the session:

```bash
python whiteboard_server.py
```

The server listens on port `8080` and accepts up to **2 clients**.

### 2. Connect clients

On each drawing machine (can be the same machine for local testing), run:

```bash
python whiteboard_client.py [SERVER_IP]
```

If no IP is provided, the client defaults to `127.0.0.1` (localhost).

**Example — two clients on the same machine:**
```bash
# Terminal 1
python whiteboard_client.py

# Terminal 2
python whiteboard_client.py
```

**Example — clients on different machines:**
```bash
python whiteboard_client.py 192.168.1.42
```

## Usage

| Control | Action |
|---|---|
| Click & drag | Draw on the canvas |
| **Color** button | Open color picker |
| **Brush Size** slider | Adjust stroke width (1–10) |
| **Clear** button | Clear the canvas for all users |

## Project Structure

```
.
├── whiteboard_server.py   # TCP server — relays drawing data between clients
└── whiteboard_client.py   # Tkinter GUI client — draws and sends/receives strokes
```

## How It Works

The server acts as a simple relay: it receives raw drawing data from one client and broadcasts it to all other connected clients. No drawing state is stored on the server, so clients that connect after drawing has started will see a blank canvas.

Each stroke is transmitted as a comma-separated message in the format:

```
x1,y1,x2,y2,color,brush_size\n
```

A special `CLEAR` message is sent when a user clicks the Clear button, triggering a canvas wipe on all connected clients.

## Limitations

- Maximum of 2 simultaneous clients (configurable via `MAX_CLIENTS` in `whiteboard_server.py`)
- No canvas state persistence — late-joining clients start with a blank canvas
- No authentication or encryption; intended for trusted local networks
