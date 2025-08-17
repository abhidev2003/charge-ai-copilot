NB: This app currently simulates data and is not the final version. Future updates will include an improved UI, integrated in-app map, Android Auto compatibility, and support for real-time data.

Also plan on adding the option to host yourself as a charging station, booking options as well as an option to filter chargers by your needed type.




# 🚗⚡ Charge-AI: Your EV Charging Co-pilot

**Charge-AI** is a full-stack proof-of-concept application designed to eliminate "range anxiety" for Electric Vehicle (EV) drivers. It acts as an intelligent co-pilot, helping users plan trips by factoring in the vehicle's current range and the real-time availability of charging stations, suggesting optimal charging stops when necessary.

The project simulates a complete ecosystem with a mobile app for the driver, a backend server for the AI logic, and a web-based car console for map visualization.


---

## ✨ Core Features

* **Firebase User Authentication**: Secure login and registration for users.
* **Real-time Location Tracking**: The mobile app continuously sends the user's location to the backend.
* **AI-Powered Route Planning**: The backend analyzes the car's range against the trip distance and intelligently suggests a stop at the nearest available charging station if the current charge is insufficient.
* **Live Charging Station Data**: Fetches and displays charging station data from the public OpenChargeMap API.
* **Hands-Free Voice Commands**: The mobile app integrates voice recognition for planning routes and checking vehicle status.
* **Simulated Car Console**: A web-based dashboard with a Leaflet.js map that visualizes the vehicle's location, the planned route, and the suggested charging stop in real-time.

---

## 🏗️ Project Architecture

The application is composed of three distinct components that communicate via HTTP requests.

```
+------------------+        +-------------------------+        +-----------------+
|                  |        |                         |        |                 |
| React Native App |-(HTTP)->|    FastAPI Backend      |<- (HTTP)-| Web Car Console |
| (Frontend)       |        |    (Python Server)      |        | (HTML/JS)       |
|                  |        |                         |        |                 |
+------------------+        +-----------+-------------+        +-----------------+
         |                                |
         |                                |
         +-----(Firebase Auth)            +-----(OpenChargeMap API)
```

---

## 🛠️ Tech Stack

| Component | Technologies & Services |
| :--- | :--- |
| **Backend** | Python 3.9+, FastAPI, Uvicorn, Pydantic, Requests |
| **Frontend** | React Native, Expo, Firebase Authentication, Expo Location, React Native Voice |
| **Car Console** | HTML, CSS, JavaScript, Leaflet.js |
| **Services** | [OpenChargeMap API](https://openchargemap.org/site/develop/api), [Firebase](https://firebase.google.com/) |
| **Deployment** | VirtualBox with Ubuntu Server (Recommended for local setup) |

---

## 🚀 Getting Started

### Prerequisites

* [Git](https://git-scm.com/)
* [Node.js](https://nodejs.org/en/) (for React Native)
* An Expo Go account and the app on your mobile device.
* [VirtualBox](https://www.virtualbox.org/) (Recommended for running the backend)
* An [OpenChargeMap API Key](https://openchargemap.org/site/develop/api)
* A [Firebase Project](https://console.firebase.google.com/) with Email/Password authentication enabled.

### Recommended Setup: Using a Virtual Machine (VM)

This is the most stable and reliable way to run the backend server without networking issues.

**Step 1: Set Up the Backend in a VM**
Follow a guide to set up a VirtualBox VM with Ubuntu Server. The key steps are:
1.  Install VirtualBox and download the Ubuntu Server `.iso`.
2.  Create a new VM (2GB RAM, 25GB disk is sufficient).
3.  Install Ubuntu Server in the VM, making sure to **install the OpenSSH server** when prompted.
4.  In the VM's VirtualBox settings, configure **Port Forwarding** under the Network tab:
    * Rule 1 (API): `TCP`, Host IP `127.0.0.1`, Host Port `8000`, Guest Port `8000`.
    * Rule 2 (SSH): `TCP`, Host IP `127.0.0.1`, Host Port `2222`, Guest Port `22`.
5.  Start the VM and connect to it from your main computer's terminal: `ssh your_vm_username@127.0.0.1 -p 2222`.
6.  Inside the VM (via SSH), install tools and clone the project:
    ```bash
    # Install Python and Git
    sudo apt update && sudo apt install python3-pip python3-venv git -y
    
    # Clone your repository
    git clone <your-repo-url>
    cd <your-repo-folder>/backend
    
    # Set up and activate Python virtual environment
    python3 -m venv venv
    source venv/bin/activate
    
    # Install dependencies
    pip install -r requirements.txt
    ```

**Step 2: Configure the Project**
1.  **Backend (`backend/`):**
    * Create a `.env` file and add your OpenChargeMap API key:
        ```
        OPENCHARGE_API_KEY="your_key_here"
        ```
2.  **Frontend (`frontend/`):**
    * Create a `.env` file and add your Firebase config and the backend URL. Since you are using a VM with port forwarding, the IP is simply `127.0.0.1`.
        ```
        EXPO_PUBLIC_API_BASE_URL="[http://127.0.0.1:8000](http://127.0.0.1:8000)"
        
        # Your Firebase project configuration
        EXPO_PUBLIC_FIREBASE_API_KEY="AIza..."
        EXPO_PUBLIC_FIREBASE_AUTH_DOMAIN="your-project.firebaseapp.com"
        # ... and so on
        ```

### 🏃 Running the Application

1.  **Start the Backend:** In your SSH terminal connected to the VM, navigate to the `backend` directory and run:
    ```bash
    source venv/bin/activate
    uvicorn main:app --host 0.0.0.0 --port 8000
    ```

2.  **Start the Frontend:** On your main computer, navigate to the `frontend` directory and run:
    ```bash
    npm install
    npx expo start
    ```
    Scan the QR code with the Expo Go app.

3.  **Launch the Car Console:** On your main computer, open the `car-console/index.html` file in a web browser. Make sure the `API_BASE_URL` in the file is set to `http://127.0.0.1:8000`.

You should now have the full application running!
