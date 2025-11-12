import socket

def test_server():
    try:
        # Create a raw socket connection
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        
        # Connect to the server
        sock.connect(('127.0.0.1', 8000))
        
        # Send HTTP request
        request = "GET /simple/ HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n"
        sock.send(request.encode())
        
        # Receive response
        response = b""
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            response += chunk
        
        sock.close()
        
        # Decode and display
        html = response.decode('utf-8', errors='ignore')
        print("SUCCESS! Raw response received:")
        print(html[:1000])
        
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    test_server()