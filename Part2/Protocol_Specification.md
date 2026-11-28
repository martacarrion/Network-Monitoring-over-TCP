# Application Protocol Specification

## 1. Overview

The Network Monitoring over TCP application uses a client-server communication protocol over TCP.

The client sends a request to the server. The server collects local network information and sends it back to the client in JSON format.

## 2. TCP Connection

- Default TCP port: `7777`
- Default server IP: `127.0.0.1`
- The server listens for incoming connections.
- The client connects to the server using its IP address and port.

## 3. Message Format

Each message consists of two parts:

1. A fixed-size binary header.
2. A JSON payload encoded in UTF-8.

The header has a total size of **9 bytes**.

| Field | Size | Description |
|---|---:|---|
| Magic number | 4 bytes | Identifies the protocol (`NMON`). |
| Message type | 1 byte | Identifies the type of message. |
| Payload length | 4 bytes | Length of the JSON payload in bytes. |

The header is created using the Python format:

`!4sBI`

- `!` means network byte order (big-endian).
- `4s` represents the 4-byte magic number.
- `B` represents the 1-byte message type.
- `I` represents the 4-byte payload length.

The maximum payload size is **1,000,000 bytes**.

## 4. Message Types

| Message type | Value | Description |
|---|---:|---|
| Request | 1 | Sent by the client to request network information. |
| Response | 2 | Sent by the server with the collected network information. |

### Request message

The client sends an empty JSON dictionary:

`{}`

### Response message

The server sends a JSON dictionary containing:

- `hostname`: name of the machine.
- `interfaces`: network interface information.
- `routes`: network routing information.

## 5. Communication Sequence

1. The server creates a TCP socket and starts listening.
2. The client connects to the server.
3. The client sends a request (message type 1).
4. The server receives and validates the request.
5. The server collects network information using the Part 1 monitoring functions.
6. The server serialises the information into JSON and sends a response (message type 2).
7. The client receives the response, validates it and saves the information in `remote_network.json`.

## 6. Message Handling and Validation

The application uses two functions to ensure complete message transmission:

- `send_all()`: sends the complete message using `sendall()`.
- `recv_exact()`: receives the requested number of bytes, even if TCP delivers the data in smaller parts.

The receiver performs the following checks:

- The magic number must be `NMON`.
- The message type must be the expected type.
- The payload length must not exceed 1,000,000 bytes.
- The JSON payload must be valid UTF-8 and valid JSON.
- The decoded JSON data must be a dictionary.

The client also checks that the response contains `hostname`, `interfaces` and `routes`, and that `interfaces` and `routes` are lists.

## 7. Error Handling

The application handles communication errors such as:

- Invalid protocol header.
- Unexpected message type.
- Invalid or excessive payload length.
- Incomplete messages or closed connections.
- Invalid JSON data.
- TCP connection errors.

When an error occurs, the application displays an error message instead of processing an invalid message.