import json
import os
import socket
import struct
import threading


class SyncManager:
    def __init__(self):
        with open("backend/settings.json", "r") as file:
            self.settings = json.load(file)
            # Gets settings

        self.sync_active = self.settings["sync_active"]
        # Gets sync status

    def start_sync(self):
        if not self.sync_active:
            # Won't run if sync is on in settings
            return

        t1 = threading.Thread(target=self.run_host, daemon=True)
        # Runs the most method for SyncHost class

        t2 = threading.Thread(target=self.run_discoverer, daemon=True)
        # Runs the method for SyncDiscoverer if device is client

        t1.start()
        t2.start()

    def run_host(self):
        # Runs SyncHost class
        instance = SyncHost()
        instance.send_files()
        # Sends the photos

    def run_discoverer(self):
        # Runs SyncDiscoverer class
        ip = self.settings["host_ip"]
        # Gets IP address of other device
        instance = SyncDiscoverer(ip)
        instance.receive_files()
        # Receives the photos


class SyncHost:
    def __init__(self):
        self.host = "0.0.0.0"
        self.port = 9999
        # Port to open
        with open("backend/settings.json", "r") as file:
            self.settings = json.load(file)
        self.synced_folders = self.settings["synced_folders"]
        # Gets synced folders for sending

    def list_files(self, folder):
        # Gets files in each of the synced folders recursively
        file_list = []
        for dirpath, _, filenames in os.walk(folder):
            for filename in filenames:
                rel_path = os.path.relpath(os.path.join(dirpath, filename),
                                           folder)
                file_list.append(rel_path)
        return file_list

    def send_files(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind((self.host, self.port))
        s.listen(1)
        # Listens for connection
        connection, address = s.accept()
        # Connects to peer

        for folder in self.synced_folders:
            files = self.list_files(folder)
            connection.sendall(struct.pack("!I", len(files)))
            # Sends number of files to be sent
            for file in files:
                filepath = os.path.join(folder, file)
                filesize = os.path.getsize(filepath)
                # Gets size of photo to be transmitted
                encoded_name = file.encode("utf-8")

                connection.sendall(struct.pack("!I", len(encoded_name)))
                connection.sendall(encoded_name)
                connection.sendall(struct.pack("!Q", filesize))
                # Sends name of photo and size

                with open(filepath, "rb") as f:
                    while True:
                        data = f.read(4096)
                        # breaks up data into 4096 byte long chunks as this
                        # is standard for transmitting
                        if not data:
                            # Breaks if there's no data to send to prevent
                            # an error
                            break
                        connection.sendall(data)

        connection.close()


class SyncDiscoverer:
    def __init__(self, ip):
        self.ip = ip
        self.port = 9999
        # Sets IP address and port to connect to
        with open("backend/settings.json", "r") as file:
            self.settings = json.load(file)
        self.synced_folders = self.settings["synced_folders"]
        # Gets synced folders for receiving

    def receive(self, sock, n):
        data = b""
        # Binary data received
        while len(data) < n:
            # Receives data until it's the amount that was signalled to be sent
            packet = sock.recv(n - len(data))
            # Gets how many bytes are left
            if not packet:
                return None
            data += packet
            # Adds data to the binary data
        return data

    def receive_files(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((self.ip, self.port))
        # Connects to host

        for folder in self.synced_folders:
            binary_file_count = self.receive(s, 4)
            # Gets in binary number of files to be received

            if len(binary_file_count) < 4:
                # Should be under 4 bytes long
                break

            file_count = struct.unpack("!I", binary_file_count)[0]
            # Converts from binary

            for _ in range(file_count):
                binary_name_length = self.receive(s, 4)
                # Gets in binary length of name of file

                if len(binary_name_length) < 4:
                    # Should be under 4 bytes long
                    break

                name_length = struct.unpack("!I", binary_name_length)[0]
                # Converts from binary


                encoded_name = self.receive(s, name_length)
                # Gets name of file in binary
                file_name = encoded_name.decode("utf-8")
                # Decodes from binary to Unicode
                binary_filesize = self.receive(s, 8)
                # Gets size of file in binary
                filesize = struct.unpack("!Q", binary_filesize)[0]
                # Converts from binary

                dest_path = os.path.join("resources/Received Photos", file_name)
                # Photos will be saved in Received Photos in resources
                os.makedirs(os.path.dirname(dest_path), exist_ok=True)
                # Creates folders that don't exist on the receiving device

                with open(dest_path, "wb") as f:
                    received = 0
                    while received < filesize:
                        # Receives data until it's the correct length
                        chunk_size = min(4096, filesize - received)
                        chunk = s.recv(chunk_size)
                        if not chunk:
                            # Breaks if no more data to receive
                            break
                        f.write(chunk)
                        # Writes photo data to file
                        received += len(chunk)
                        # Increases the count for amount of data received
        s.close()
        # Closes connection
