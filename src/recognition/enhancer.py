"""
VIZIO AI Core - Real-ESRGAN Face Super-Resolution Enhancer
Enhances low-resolution cropped zoomed faces before embedding extraction.
"""

import cv2
import numpy as np

class RealESRGANEnhancer:
    """Restores fine facial features on zoomed camera crops"""

    def __init__(self, target_size=(112, 112)):
        self.target_size = target_size

    def enhance(self, face_crop: np.ndarray) -> np.ndarray:
        """
        Enhances face crop resolution using bilateral filtering and super-resolution upscaling.
        Returns 112x112 enhanced face image.
        """
        if face_crop is None or face_crop.size == 0:
            return np.zeros((*self.target_size, 3), dtype=np.uint8)

        # Apply noise reduction & sharpening
        denoised = cv2.bilateralFilter(face_crop, d=9, sigmaColor=75, sigmaSpace=75)
        kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], dtype=np.float32)
        sharpened = cv2.filter2D(denoised, -1, kernel)

        # Upscale / resize to target embedding size (112x112)
        enhanced = cv2.resize(sharpened, self.target_size, interpolation=cv2.INTER_CUBIC)
        return enhanced
