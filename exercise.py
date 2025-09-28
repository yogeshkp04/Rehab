from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import cv2
import numpy as np
import mediapipe as mp
from datetime import datetime
import base64

app = FastAPI()

# Allow CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Set to ["http://localhost:PORT"] for more security
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic schema for incoming frame
class FrameData(BaseModel):
    frame: str  # base64 encoded JPEG image

# ----------------- MediaPipe Setup -----------------
mp_pose = mp.solutions.pose
pose = mp_pose.Pose()
mp_drawing = mp.solutions.drawing_utils

# ----------------- Bicep Analyzer Class -----------------
def calculate_angle(p1, p2, p3):
    p1 = np.array(p1)
    p2 = np.array(p2)
    p3 = np.array(p3)

    angle = np.arctan2(p3[1]-p2[1], p3[0]-p2[0]) - np.arctan2(p1[1]-p2[1], p1[0]-p2[0])
    angle = np.abs(angle * 180.0 / np.pi)
    return angle if angle <= 180 else 360 - angle

class BicepPoseAnalysis:
    def __init__(self):
        self.counter = 0
        self.stage = "down"
        self.peak_contraction_angle = 1000
        self.loose_upper_arm = False

    def analyze(self, landmarks):
        try:
            right_shoulder = [landmarks[12].x, landmarks[12].y]
            right_elbow = [landmarks[14].x, landmarks[14].y]
            right_wrist = [landmarks[16].x, landmarks[16].y]

            angle = int(calculate_angle(right_shoulder, right_elbow, right_wrist))

            # Count logic
            if angle > 160:
                self.stage = "down"
            elif angle < 40 and self.stage == "down":
                self.stage = "up"
                self.counter += 1

            return self.counter
        except:
            return self.counter

# Singleton analyzer object
analyzer = BicepPoseAnalysis()

# ----------------- Routes -----------------

@app.post("/process_frame") 
async def process_frame(data: FrameData):
    try:
        # Decode base64 image
        img_bytes = base64.b64decode(data.frame)
        np_arr = np.frombuffer(img_bytes, np.uint8)
        frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        frame = cv2.flip(frame, 1)  # mirror
        
        height, width, _ = frame.shape
        
        # MediaPipe Pose
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(rgb)
        
        landmarks_pixel = []
        if results.pose_landmarks:
            rep_count = analyzer.analyze(results.pose_landmarks.landmark)
            
            # Convert landmarks to pixel coordinates with proper object format
            for lm in results.pose_landmarks.landmark:
                x = int(lm.x * width)
                y = int(lm.y * height)
                landmarks_pixel.append({"x": x, "y": y})  # Send as objects with x,y properties
        else:
            rep_count = analyzer.counter
        
        return {
            "rep_count": rep_count,
            "landmarks": landmarks_pixel
        }
    
    except Exception as e:
        return {"error": str(e)}

@app.get("/reset_counter")
async def reset_counter():
    analyzer.counter = 0
    analyzer.stage = "down"
    return {"status": "Counter reset"}
