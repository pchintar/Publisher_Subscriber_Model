import socket
import threading
import json

HOST = '127.0.0.1'
PORT = 9000

class Server:
    def __init__(self):
        self.rooms = {}  # topic -> list of connections
        self.lock = threading.Lock()

    def run(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind((HOST, PORT))
        s.listen()
        print(f'Server on {HOST}:{PORT}')

        while True:
            conn, addr = s.accept()
            print(f'Client from {addr}')
            threading.Thread(target=self.handle, args=(conn,), daemon=True).start()

    def handle(self, conn):
        while True:
            try:
                data = conn.recv(4096).decode()
                if not data:
                    break
                msg = json.loads(data)

                if msg['action'] == 'sub':
                    topic = msg['topic']
                    with self.lock:
                        if topic not in self.rooms:
                            self.rooms[topic] = []
                        self.rooms[topic].append(conn)
                    print(f'Client subbed to {topic}')

                elif msg['action'] == 'pub':
                    topic = msg['topic']
                    content = msg['content']
                    print(f'Publish to {topic}: {content}')
                    with self.lock:
                        if topic in self.rooms:
                            for c in self.rooms[topic]:
                                try:
                                    c.send(json.dumps({
                                        'topic': topic,
                                        'content': content
                                    }).encode())
                                except:
                                    pass
            except:
                break
        conn.close()

if __name__ == '__main__':
    Server().run()
