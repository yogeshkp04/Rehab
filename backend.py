from fastapi import FastAPI, Request, BackgroundTasks
from fastapi.templating import Jinja2Templates
import requests
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import cv2
import numpy as np
import mediapipe as mp
from datetime import datetime
import base64
import math
import subprocess

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

app_id = "79b17584"
app_key = "ee5dc433bcdac387d5ffd658388a6e4f"

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("header.html", {"request": request})

@app.get("/chat")
async def chat_page(request: Request):
    return templates.TemplateResponse("chat.html", {"request": request})

@app.get("/healMeal")
async def healMeal(request: Request):
    return templates.TemplateResponse("healMeal.html", {"request": request})

@app.get("/rehabHub")
def rehabHub(request: Request):
    return templates.TemplateResponse("rehabHub.html", {"request": request})

@app.get("/patientAccount")
def patientAccount(request: Request):
    return templates.TemplateResponse("patient_account.html", {"request": request})

@app.get("/exercise")
def exercise_page(request: Request):
    return templates.TemplateResponse("exercise.html", {"request": request})

@app.get("/docSearch")
def docSearch(request: Request):
    return [{
        "Protein": "8+ years experience",
        "Fat": "Orthopedic Surgeon",
        "Carbs": "Apollo Clinic, Bangalore",
        "Calories": "₹500",
        "image": "https://static.vecteezy.com/system/resources/thumbnails/026/375/249/small_2x/ai-generative-portrait-of-confident-male-doctor-in-white-coat-and-stethoscope-standing-with-arms-crossed-and-looking-at-camera-photo.jpg",
        "name": "Bro"
    }]

@app.post("/getMeal")
async def getMeal(request: Request):
    url = f"https://api.edamam.com/api/meal-planner/v1/{app_id}/select?type=public"
    headers = {
        "Content-Type": "application/json",
        "Edamam-Account-User": "Lohithp1"
    }
    params = {
        "app_id": app_id,
        "app_key": app_key
    }
    data = await request.json()
    days = data.get("days")
    min_cal = data.get("minCalorie")
    max_cal = data.get("maxCalorie")
    payload = {
        "size": days,
        "plan": {
            "accept": {"all": []},
            "fit": {"ENERC_KCAL": {"min": min_cal, "max": max_cal}},
            "sections": {
                "Breakfast": {"accept": {"all": [{"meal": ["breakfast"]}]}},
                "Lunch": {"accept": {"all": [{"meal": ["lunch/dinner"]}]}},
                "Dinner": {"accept": {"all": [{"meal": ["lunch/dinner"]}]}}
            }
        }
    }
    response = requests.post(url, params=params, headers=headers, json=payload)
    data = response.json()
    meals = ["Breakfast", "Lunch", "Dinner"]
    mealLinks = []
    mealList = []
    for item in data["selection"]:
        for meal in meals:
            link = item["sections"][meal]["_links"]["self"]["href"]
            mealLinks.append(link)
    for link in mealLinks:
        res = requests.get(link, params=params, headers=headers).json()
        nutrition = res["recipe"]["totalNutrients"]
        mealList.append({
            "Protein": round(nutrition["PROCNT"]["quantity"], 2),
            "P_unit": nutrition["PROCNT"]["unit"],
            "Fat": round(nutrition["FAT"]["quantity"], 2),
            "F_unit": nutrition["FAT"]["unit"],
            "Carbs": round(nutrition["CHOCDF"]["quantity"], 2),
            "C_unit": nutrition["CHOCDF"]["unit"],
            "Calories": round(nutrition["ENERC_KCAL"]["quantity"], 2),
            "K_unit": nutrition["ENERC_KCAL"]["unit"],
            "image": res["recipe"]["image"],
            "name": res["recipe"]["label"]
        })
    return JSONResponse(content=mealList)

class FrameData(BaseModel):
    frame: str

mp_pose = mp.solutions.pose
pose = mp_pose.Pose()
mp_drawing = mp.solutions.drawing_utils

class BicepPoseAnalysis:
    def __init__(self):
        self.counter = 0
        self.stage = "down"

    def analyze(self, landmarks):
        try:
            shoulder = [landmarks[12].x, landmarks[12].y]
            elbow = [landmarks[14].x, landmarks[14].y]
            wrist = [landmarks[16].x, landmarks[16].y]
            angle = int(calculate_angle(shoulder, elbow, wrist))
            if angle > 160:
                self.stage = "down"
            elif angle < 40 and self.stage == "down":
                self.stage = "up"
                self.counter += 1
            return self.counter
        except:
            return self.counter

def calculate_angle(p1, p2, p3):
    p1, p2, p3 = map(np.array, (p1, p2, p3))
    angle = np.arctan2(p3[1]-p2[1], p3[0]-p2[0]) - np.arctan2(p1[1]-p2[1], p1[0]-p2[0])
    angle = np.abs(angle * 180.0 / np.pi)
    return angle if angle <= 180 else 360 - angle

analyzer = BicepPoseAnalysis()

@app.post("/process_frame")
async def process_frame(data: FrameData):
    try:
        img_bytes = base64.b64decode(data.frame)
        np_arr = np.frombuffer(img_bytes, np.uint8)
        frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        frame = cv2.flip(frame, 1)
        height, width, _ = frame.shape
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(rgb)
        landmarks_pixel = []
        if results.pose_landmarks:
            rep_count = analyzer.analyze(results.pose_landmarks.landmark)
            for lm in results.pose_landmarks.landmark:
                x, y = int(lm.x * width), int(lm.y * height)
                landmarks_pixel.append({"x": x, "y": y})
        else:
            rep_count = analyzer.counter
        return {"rep_count": rep_count, "landmarks": landmarks_pixel}
    except Exception as e:
        return {"error": str(e)}

@app.get("/reset_counter")
async def reset_counter():
    analyzer.counter = 0
    analyzer.stage = "down"
    return {"status": "Counter reset"}

@app.api_route("/game", methods=["GET", "POST"])
async def game(request: Request):
    if request.method == "GET":
        return templates.TemplateResponse("game.html", {"request": request})
    else:
        try:
            result = subprocess.run(["python", "game.py"], capture_output=True, text=True)
            return JSONResponse(content={
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            })
        except Exception as e:
            return JSONResponse(content={"error": str(e)})
@app.post("/stroke")
def run_stroke_test():
    try:
        subprocess.Popen(["python", "ping.py"])  # Launch ping.py
        return JSONResponse(content={"message": "Stroke test launched!"})
    except Exception as e:
        return JSONResponse(content={"message": "Error launching stroke test", "error": str(e)})