import os
from src.app import app, socketio

# starting the server
if __name__ == "__main__":
    port = 5000
    print("Starting Vanshi Care at http://localhost:" + str(port))
    socketio.run(app, host="127.0.0.1", port=port, debug=True)
