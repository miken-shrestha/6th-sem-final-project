import socket

print("Testing server with raw sockets...")

try:
    # Create socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(10)
    
    print("Connecting to 127.0.0.1:9000...")
    sock.connect(('127.0.0.1', 9000))
    print("Connected!")
    
    # Request with trailing slash (the final URL)
    request = "GET /simple/ HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n"
    print("Sending request to /simple/...")
    sock.send(request.encode())
    
    # Receive response
    response = b""
    while True:
        try:
            data = sock.recv(1024)
            if not data:
                break
            response += data
        except socket.timeout:
            break
    
    sock.close()
    
    # Display response
    if response:
        print("SUCCESS! Received response:")
        decoded = response.decode('utf-8', errors='ignore')
        print(decoded[:2000])  # Show more content
        
        # Check if we got the actual HTML
        if "Gold Price Predictor MVP" in decoded:
            print("\n🎉 SUCCESS! MVP IS WORKING! 🎉")
        else:
            print("\nGot response but no MVP form found")
    else:
        print("No response received")
        
except Exception as e:
    print(f"ERROR: {e}")