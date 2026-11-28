# Network Monitoring over TCP

## 1. Project Description

This project implements a TCP client/server application for remote network monitoring.

The server collects local network information, including:
- Hostname
- Network interfaces
- IP addresses
- MAC addresses
- MTU and interface status
- Network routes

The collected information is converted into JSON and transmitted to the client using a custom application protocol with a binary header.

The client receives and validates the information, displays selected data and saves it into a JSON file.

## 2. Project Structure

```text
Network-Monitoring-over-TCP/
│
├── Part1/
│   ├── localmon.py
│   └── local_network.json
│
└── Part2/
    ├── remotemon.py
    ├── remote_network.json
    └── README.md
```

## 3. Requirements

- Python 3
- Linux Ubuntu
- Standard Python libraries:
  - socket
  - argparse
  - json
  - struct
  - os
  - sys

The Linux `ip` command is also required to collect network information.

## 4. Running the Application

Open two terminal windows and navigate to the Part2 directory.

### Server

In the first terminal, run:

```bash
python3 remotemon.py -r
```

The server starts listening on port 7777 by default.

### Client

In the second terminal, run:

```bash
python3 remotemon.py -t
```

The client connects to the server using the default address `127.0.0.1` and port `7777`.

### Custom IP address and port

The server and client can use a custom TCP port.

Example:

```bash
python3 remotemon.py -r -p 8000
```

Client:

```bash
python3 remotemon.py -t -ip 127.0.0.1 -p 8000
```

## 5. Application Protocol

The application uses a fixed-size binary header followed by a JSON payload.

The header contains:
- A 4-byte magic value (`NMON`).
- A 1-byte message type.
- A 4-byte unsigned payload length.

The protocol uses network byte order (big-endian).

Message types:
- Type 1: Client request.
- Type 2: Server response.

## 6. Output

After a successful communication, the client:
- Displays the received hostname.
- Displays the number of network interfaces and routes.
- Reports the JSON message size in bytes.
- Saves the received information in `remote_network.json`.

## 7. Error Handling

The application includes checks for:
- Invalid protocol headers.
- Unsupported message types.
- Invalid message lengths.
- Incomplete TCP messages.
- Invalid JSON structures.
- Connection and communication errors.
- Invalid command-line arguments.
