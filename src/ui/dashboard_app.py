"""
VIZIO Dashboard Desktop Launcher Module
Provides helpers to launch the VIZIO control center and preview live HUD stream overlays.
"""

import sys
import os
import webbrowser
import threading
import time
import cv2
import numpy as np

from src.ui.hud_overlay import VizioHUDOverlay

def launch_web_dashboard(port: int = 8000):
    """Opens the VIZIO web dashboard in the default web browser"""
    url = f"http://127.0.0.1:{port}"
    print(f"[*] Opening VIZIO Dashboard at {url} ...")
    webbrowser.open(url)

def run_hud_demo_window(camera_source: int = 0):
    """
    Launches an interactive OpenCV window demonstrating the VIZIO HUD overlay,
    mouse scroll-wheel 2.5x zoom reticle, and pinned identity profile cards.
    """
    print("[*] Launching VIZIO Desktop HUD Overlay Window (Press 'q' to exit)...")
    hud = VizioHUDOverlay(camera_name="CAM_01 Main")
    
    # Pin sample card
    hud.pin_profile_card("EMP001", "Aritra Mukhopadhyay", "Present", {
        "dept": "AIML",
        "role": "Lead Architect",
        "class": "B.Tech CSE",
        "blood": "O+"
    })
    
    # Pin outsider card
    hud.pin_profile_card("OUTSIDER", "Unknown Intruder", "Alert", {
        "liveness": "Passed",
        "action": "Admin Email Sent",
        "score": "0.42 (< 0.75)"
    }, is_outsider=True)

    cap = cv2.VideoCapture(camera_source)
    
    def mouse_callback(event, x, y, flags, param):
        hud.set_reticle_center((x, y))
        if event == cv2.EVENT_MOUSEWHEEL:
            delta = flags
            if delta > 0:
                hud.set_zoom_factor(hud.zoom_factor + 0.5)
            else:
                hud.set_zoom_factor(hud.zoom_factor - 0.5)

    cv2.namedWindow("VIZIO AI Surveillance HUD", cv2.WINDOW_NORMAL)
    cv2.setMouseCallback("VIZIO AI Surveillance HUD", mouse_callback)

    while True:
        ret, frame = cap.read()
        if not ret:
            # Create synthetic canvas if webcam is unavailable
            frame = np.zeros((720, 1280, 3), dtype=np.uint8)
            cv2.putText(frame, "CCTV STREAM ACTIVE", (480, 360), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (80, 80, 80), 2)

        # Sample face box simulation
        sample_faces = [
            {"bbox": (350, 200, 120, 120), "name": "Aritra Mukhopadhyay", "score": 0.98, "is_outsider": False},
            {"bbox": (750, 280, 110, 110), "name": "Intruder", "score": 0.42, "is_outsider": True}
        ]

        rendered = hud.render_hud(frame, detected_faces=sample_faces)
        cv2.imshow("VIZIO AI Surveillance HUD", rendered)

        key = cv2.waitKey(30) & 0xFF
        if key == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run_hud_demo_window()
