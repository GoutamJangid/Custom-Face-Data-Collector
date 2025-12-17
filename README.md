# Custom Face Data Collector 📸

A robust, multi-threaded Windows application designed to crowdsource labeled facial expression datasets for Deep Learning research. 

I built this tool to solve the **"Data Scarcity"** problem for Indian faces in standard datasets (like FER-2013). Instead of relying on static internet images, this tool captures real-world webcam data with varied lighting and natural expressions.

## 🚀 Key Features

* **Multi-Threaded Architecture:** Decoupled the UI rendering (Main Thread) from file I/O operations (Worker Thread) to ensure the camera feed never lags while saving high-resolution images.
* **Automated Labeling:** Uses a state-machine approach to guide users through 7 specific emotions, automatically organizing data into labeled folders.
* **Production Deployment:** Packaged as a standalone 55MB `.exe` using **PyInstaller**, allowing non-technical users to run the app without installing Python or dependencies.
* **Fail-Safe Persistence:** Implements robust error handling to auto-save collected data to the Desktop if the application crashes or is interrupted.

## 🛠️ Tech Stack

* **Language:** Python 3.9
* **Computer Vision:** OpenCV (`cv2`), Haar Cascades
* **Concurrency:** `threading` module (Daemon threads)
* **System Interaction:** `os`, `shutil`, `ctypes` (WinAPI)
* **Deployment:** PyInstaller

## ⚙️ How It Works

1.  **Initialization:** Loads Haar Cascade classifiers and warms up the webcam.
2.  **User Guidance:** Displays prompts for specific emotions (e.g., "Show Surprise").
3.  **Capture Loop:** * Detects faces in real-time.
    * Captures 20 frames per emotion.
    * Background thread saves images to `temp/` directory.
4.  **Finalization:** Compresses the dataset into a strictly named ZIP file (Timestamped) and saves it to the user's Desktop.

## 🔧 Installation & Usage

### Option A: Run from Source
1.  Clone the repository:
    ```bash
    git clone [https://github.com/GoutamJangid/Custom-Face-Data-Collector.git](https://github.com/GoutamJangid/Custom-Face-Data-Collector.git)
    cd Custom-Face-Data-Collector
    ```
2.  Install dependencies:
    ```bash
    pip install opencv-python
    ```
3.  Run the collector:
    ```bash
    python friend_collector.py
    ```

### Option B: Build Executable (exe)
To create the standalone file yourself:
1.  Install PyInstaller: `pip install pyinstaller`
2.  Run the build command:
    ```bash
    pyinstaller EmotionCapture.spec
    ```

## 📂 Project Structure

```text
├── friend_collector.py      # Main application logic (Threading + CV)
├── haarcascade...xml        # Pre-trained face detector model
├── camera.ico               # App Icon
├── EmotionCapture.spec      # PyInstaller build configuration
└── README.md                # Documentation
