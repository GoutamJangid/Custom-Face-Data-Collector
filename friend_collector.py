import cv2
import os
import time
import threading
import queue
import shutil
import sys
import ctypes
from datetime import datetime

# --- CONFIGURATION ---
BLUR_THRESHOLD = 100.0 

class FriendCollector:

    def resource_path(self, relative_path):
        """ Get absolute path to resource, works for dev and for PyInstaller """
        try:
            # PyInstaller creates a temp folder and stores path in _MEIPASS
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")
        return os.path.join(base_path, relative_path)

    def __init__(self):
        # --- BULLETPROOF PATH: Always save to Desktop ---
        # Get the path to the User's Desktop
        home = os.path.expanduser("~")
        self.desktop_path = os.path.join(home, "Desktop")
        
        # Create a specific folder on the Desktop so it's easy to find
        self.output_dir = os.path.join(self.desktop_path, "Gautam_AI_Data")
        # -----------------------------------------------

        self.cap = cv2.VideoCapture(0)
        
        # XML Loading (Standard)
        bundled_xml = self.resource_path('haarcascade_frontalface_default.xml')
        self.face_cascade = cv2.CascadeClassifier(bundled_xml)
        
        if self.face_cascade.empty():
            default_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            self.face_cascade = cv2.CascadeClassifier(default_path)

        self.save_queue = queue.Queue()
        self.is_running = True
        self.writer_thread = threading.Thread(target=self._file_writer_worker, daemon=True)
        self.writer_thread.start()

        self.emotions = ["neutral", "happy", "sad", "surprise", "fear", "disgust", "angry"]
        
    def _file_writer_worker(self):
        while self.is_running:
            try:
                task = self.save_queue.get(timeout=1)
                if task['type'] == 'save_image':
                    cv2.imwrite(task['path'], task['data'])
                elif task['type'] == 'backup':
                    self._perform_local_backup()
                self.save_queue.task_done()
            except queue.Empty:
                continue

    def is_blurry(self, image):
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        score = cv2.Laplacian(gray, cv2.CV_64F).var()
        return score < BLUR_THRESHOLD

    def save_image_async(self, face_img, emotion):
        if self.is_blurry(face_img): return False
        
        directory = os.path.join(self.output_dir, emotion)
        os.makedirs(directory, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filepath = os.path.join(directory, f"{emotion}_{timestamp}.jpg")
        
        self.save_queue.put({'type': 'save_image', 'data': face_img, 'path': filepath})
        return True

    def _perform_local_backup(self):
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # The zip file will be named "Gautam_Data_[Time].zip"
            # It will be saved directly on the Desktop (outside the folder)
            zip_name = os.path.join(self.desktop_path, f"Gautam_Data_{timestamp}")
            
            # Create zip
            shutil.make_archive(zip_name, 'zip', self.output_dir)
            
            # SUCCESS POPUP - Clearly tells them check Desktop
            success_msg = (f"DONE! \n\n"
                           f"I have saved a ZIP file on your DESKTOP named:\n"
                           f"'Gautam_Data_{timestamp}.zip'\n\n"
                           f"Please email this file to Gautam.\n"
                           f"Thank you!")
            ctypes.windll.user32.MessageBoxW(0, success_msg, "Success", 0x40)
            
        except Exception as e:
            # Error Popup
            error_msg = f"Failed to save to Desktop!\nError: {str(e)}"
            ctypes.windll.user32.MessageBoxW(0, error_msg, "Error", 0x10)
    def draw_ui(self, frame, text, subtext="", color=(255, 255, 255)):
        # --- Helper function defines the border logic ---
        def draw_bordered(img, txt, pos, scale, thick, text_color):
            # 1. Draw Black Border (Thicker, behind)
            cv2.putText(img, txt, pos, cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), thick + 3)
            # 2. Draw Colored Text (Thinner, on top)
            cv2.putText(img, txt, pos, cv2.FONT_HERSHEY_SIMPLEX, scale, text_color, thick)

        h, w = frame.shape[:2]
        
        # 1. Main Text & Subtext (Existing code)
        draw_bordered(frame, text, (20, 50), 1.0, 2, color)
        if subtext:
            draw_bordered(frame, subtext, (20, 90), 0.7, 2, color)

        # 2. WATERMARK WITH BORDER (Final addition)
        # Uses draw_bordered so it gets the black outline too!
        draw_bordered(frame, "App by Gautam", (w - 200, h - 20), 0.6, 1, (0, 255, 255))
        
    def run(self):
        print("--- Face Data Collector ---")
        print("Instructions: Look at the camera. Press SPACE to capture.")
        
        for emotion in self.emotions:
            retake = True
            while retake:
                while True:
                    ret, frame = self.cap.read()
                    if not ret: break
                    display = frame.copy()
                    self.draw_ui(display, f"Emotion: {emotion.upper()}", "Press SPACE to start", (0, 255, 255))
                    cv2.imshow("Collector", display)
                    key = cv2.waitKey(1) & 0xFF
                    if key == ord('q'): self.cleanup(); return
                    if key == 32: break 

                # Capture Phase (Simplified for brevity)
                for i in range(3, 0, -1):
                    for _ in range(10):
                        ret, frame = self.cap.read()
                        display = frame.copy()
                        cv2.putText(display, str(i), (250, 250), cv2.FONT_HERSHEY_DUPLEX, 4, (0,0,255), 4)
                        cv2.imshow("Collector", display)
                        cv2.waitKey(100)

                captured = 0
                start = time.time()
                while captured < 20 and (time.time() - start < 10):
                    ret, frame = self.cap.read()
                    if not ret: break
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
                    display = frame.copy()
                    
                    if len(faces) > 0:
                        x, y, w, h = max(faces, key=lambda b: b[2] * b[3])
                        face_roi = gray[y:y+h, x:x+w]
                        if self.save_image_async(face_roi, emotion):
                            captured += 1
                            cv2.rectangle(display, (x,y), (x+w,y+h), (0,255,0), 2)
                        else:
                            cv2.rectangle(display, (x,y), (x+w,y+h), (0,0,255), 2)
                    
                    self.draw_ui(display, f"Capturing: {captured}/20")
                    cv2.imshow("Collector", display)
                    cv2.waitKey(50)

                # Review Phase
                while True:
                    ret, frame = self.cap.read()
                    display = frame.copy()
                    self.draw_ui(display, f"Done: {emotion}", "'c' Continue, 'r' Retake", (255, 255, 0))
                    cv2.imshow("Collector", display)
                    key = cv2.waitKey(1) & 0xFF
                    if key == ord('c'): retake = False; break
                    if key == ord('r'): retake = True; break
                    if key == ord('q'): self.cleanup(); return

        self.save_queue.put({'type': 'backup'})
        self.cleanup()

    def cleanup(self):
        self.is_running = False
        self.cap.release()
        cv2.destroyAllWindows()
        self.writer_thread.join()
        
        # --- NEW SUCCESS POPUP (Replaces input()) ---
        # 0x40 is the code for the "Information" icon (i)
        ctypes.windll.user32.MessageBoxW(0, "Data Collection Complete!\n\nPlease email the ZIP file to Gautam.", "Success", 0x40)
        
if __name__ == "__main__":
    app = FriendCollector()
    app.run()
