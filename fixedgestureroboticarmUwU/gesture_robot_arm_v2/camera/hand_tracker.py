"""Small MediaPipe hand-tracking wrapper."""
import math
import cv2
import mediapipe as mp
from arm.controller import HandState


class HandTracker:
    def __init__(self):
        self.hands_api = mp.solutions.hands
        self.hands = self.hands_api.Hands(
            static_image_mode=False, max_num_hands=1, model_complexity=1,
            min_detection_confidence=0.65, min_tracking_confidence=0.65)
        self.drawer = mp.solutions.drawing_utils

    def read(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self.hands.process(rgb)
        if not result.multi_hand_landmarks:
            return None
        hand = result.multi_hand_landmarks[0]
        pts = [(p.x, p.y, p.z) for p in hand.landmark]
        center = tuple(sum(pts[i][j] for i in [0, 5, 9, 13, 17]) / 5
                       for j in [0, 1])
        palm_size = math.hypot(pts[9][0] - pts[0][0], pts[9][1] - pts[0][1])
        roll = math.atan2(pts[17][1] - pts[5][1], pts[17][0] - pts[5][0])
        tips = [8, 12, 16, 20]
        openness = sum(math.hypot(pts[t][0] - pts[0][0],
                                  pts[t][1] - pts[0][1]) for t in tips) / 4
        open_palm = openness / max(palm_size, 1e-6) > 1.45
        self.drawer.draw_landmarks(frame, hand, self.hands_api.HAND_CONNECTIONS)
        return HandState(center[0], center[1], palm_size, roll, open_palm)

    def close(self):
        self.hands.close()
