
import argparse
import socket
import os
import sys
import json
import struct

# Add Part1 folder to Python search path
part1_path = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "Part1")
)
# os.path.dirname(__file__) obtiene la carpeta donde está remotemon.py
# os.path.join(..., "..", "Part1") localiza la carpeta Part1
# sys.path.append()
  
sys.path.append(part1_path)

import localmon
# Application protocol settings
MAGIC = b"NMON" #4 bytes
HEADER_FORMAT = "!4sBI" 
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)
MAX_MESSAGE_SIZE = 1000000


def send_all(sock, data):
    sock.sendall(data)


def recv_exact(sock, length):
    data = b""

    while len(data) < length:
        part = sock.recv(length - len(data))

        if not part:
            raise ConnectionError("Connection closed before message was complete")

        data += part

    return data


def send_message(sock, message_type, data):
    # Convert dictionary to JSON bytes
    json_text = json.dumps(data)
    payload = json_text.encode("UTF-8")

    if len(payload) > MAX_MESSAGE_SIZE:
        raise ValueError("Message is too large")

    # Create binary header
    header = struct.pack(
        HEADER_FORMAT,
        MAGIC,
        message_type,
        len(payload)
    )

    # Send header and payload
    send_all(sock, header + payload)


def receive_message(sock, expected_type):
    # Receive and unpack header
    header = recv_exact(sock, HEADER_SIZE)
    magic, message_type, payload_length = struct.unpack(
        HEADER_FORMAT, header
    )

    # Validate header
    if magic != MAGIC:
        raise ValueError("Invalid protocol header")

    if message_type != expected_type:
        raise ValueError("Unexpected message type")

    if payload_length > MAX_MESSAGE_SIZE:
        raise ValueError("Invalid message length")

    # Receive JSON payload
    payload = recv_exact(sock, payload_length)

    json_text = payload.decode("UTF-8")
    data = json.loads(json_text)

    # Validate JSON structure
    if type(data) != dict:
        raise ValueError("Invalid JSON structure")

    return data, payload_length

def run_server(args):

    serverSock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    socketAddr = ("", args.p)
    serverSock.bind(socketAddr)
    serverSock.listen(1)

    print("Server listening on port:", args.p)

    while True:
        print("Waiting for client to connect...")

        connectSock, addr = serverSock.accept()

        print("Client connected:", addr)

        try:
            # Receive client request
            request, size = receive_message(connectSock, 1)

            if type(request) != dict:
                raise ValueError("Invalid request")

            print("Client request received successfully.")

            print("Client request received successfully.")

            # Collect network information
            network_data = collect_network_data()

            if network_data is not None:
                # Send monitoring information
                send_message(connectSock, 2, network_data)
                print("Network information sent successfully.")

        except (ValueError, ConnectionError, OSError, json.JSONDecodeError) as error:
            print("Communication error:", error)

        finally:
            connectSock.close()

def run_client(args):

    clientSock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    serverAddr = (args.ip, args.p)

    try:
        # Connect to server
        clientSock.connect(serverAddr)

        print("Connected to server:", serverAddr)

        # Send request
        request = {}
        send_message(clientSock, 1, request)

        print("Request sent successfully.")

        # Receive server response
        network_data, message_size = receive_message(clientSock, 2)

                # Validate received network information
        if "hostname" not in network_data:
            raise ValueError("Missing hostname")

        if "interfaces" not in network_data:
            raise ValueError("Missing interfaces")

        if "routes" not in network_data:
            raise ValueError("Missing routes")

        if type(network_data["interfaces"]) != list:
            raise ValueError("Invalid interfaces data")

        if type(network_data["routes"]) != list:
            raise ValueError("Invalid routes data")

        print("Network information received successfully.")
        print("JSON message size:", message_size, "bytes")

        # Save received information
        with open("remote_network.json", "w") as file:
            json.dump(network_data, file, indent=4)

        print("Data saved to remote_network.json")

        # Display selected information
        print("\nREMOTE NETWORK INFORMATION")
        print("---------------------------")
        print("Hostname:", network_data["hostname"])
        print("Number of interfaces:", len(network_data["interfaces"]))
        print("Number of routes:", len(network_data["routes"]))

        print("Validation successful.")

    except (ValueError, ConnectionError, OSError, json.JSONDecodeError) as error:
        print("Client error:", error)

    finally:
        clientSock.close()

def collect_network_data():

    # Get hostname
    hostname = localmon.get_hostname()

    # Get network interfaces
    interfaces = localmon.get_interfaces()

    # Get network routes
    routes = localmon.get_routes()

    # Check if information was collected successfully
    if interfaces is None or routes is None:
        print("Error: network information could not be collected.")
        return None

    # Store all information in a dictionary
    data = {
        "hostname": hostname,
        "interfaces": interfaces,
        "routes": routes
    }

    return data


def main():
    parser = argparse.ArgumentParser(
        description="Remote Network Monitoring Tool"
    )

    # Select application mode
    mode = parser.add_mutually_exclusive_group(required=True) #significa que las opciones del grupo son incompatibles y require=True significa que debemos seleccionar obligatoriamente una. 

    mode.add_argument(
        "-r",
        action="store_true",
        help="Run in server mode"
    )

    mode.add_argument(
        "-t",
        action="store_true",
        help="Run in client mode"
    )

    # Configure TCP port
    parser.add_argument(
        "-p",
        type=int,
        default=7777,
        help="TCP port (default: 7777)"
    )

    # Configure server IP address
    parser.add_argument(
        "-ip",
        default="127.0.0.1",
        help="Server IP address (default: 127.0.0.1)"
    )

    args = parser.parse_args()#analiza los argumentos que hemos escrito al ejecutar el programa y los almacena en el objeto args
    if args.p < 1 or args.p > 65535:
        parser.error("Port must be between 1 and 65535")

    if args.r:
        run_server(args)

    elif args.t:
        run_client(args)


if __name__ == "__main__":
    main()
