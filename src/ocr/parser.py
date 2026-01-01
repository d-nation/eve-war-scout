"""
OCR text extraction from screenshots using Tesseract.
Includes image preprocessing for better accuracy.
"""

import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
from typing import List


class OCRParser:
    """Extracts text from images using Tesseract OCR."""

    def __init__(self):
        """Initialize the OCR parser."""
        pass

    def preprocess_image(self, image: Image.Image) -> Image.Image:
        """
        Preprocess image for better OCR accuracy.
        Optimized for Eve Online overview (white text on dark background).

        Args:
            image: PIL Image to preprocess

        Returns:
            Preprocessed PIL Image
        """
        import numpy as np
        import cv2

        # Upscale 3x for better OCR (Eve UI text is quite small)
        width, height = image.size
        image = image.resize((width * 3, height * 3), Image.LANCZOS)

        # Convert to numpy array for OpenCV processing
        img_array = np.array(image)

        # Convert to grayscale if needed
        if len(img_array.shape) == 3:
            img_gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        else:
            img_gray = img_array

        # Use Otsu's thresholding to create clean binary image
        # This automatically finds the best threshold and eliminates shadows/halos
        _, img_binary = cv2.threshold(img_gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        # Invert so text is dark on light (Tesseract prefers this)
        img_binary = cv2.bitwise_not(img_binary)

        # Optional: denoise with morphological operations
        kernel = np.ones((2, 2), np.uint8)
        img_binary = cv2.morphologyEx(img_binary, cv2.MORPH_CLOSE, kernel)

        # Convert back to PIL Image
        image = Image.fromarray(img_binary)

        return image

    def extract_text(self, image: Image.Image, preprocess: bool = True, debug_path: str = None) -> str:
        """
        Extract text from image using Tesseract OCR.

        Args:
            image: PIL Image to extract text from
            preprocess: Whether to preprocess the image
            debug_path: Optional path to save preprocessed image for debugging

        Returns:
            Extracted text as string
        """
        original_image = image
        if preprocess:
            image = self.preprocess_image(image)

            # Save preprocessed image for debugging (overwrite previous)
            if debug_path:
                # Always save as latest_capture_preprocessed.png
                import os
                debug_dir = os.path.dirname(debug_path)
                preprocessed_path = os.path.join(debug_dir, "latest_capture_preprocessed.png")
                image.save(preprocessed_path)
                print(f"DEBUG: Saved preprocessed image to {preprocessed_path}")

        try:
            # Check if tesseract is available
            try:
                version = pytesseract.get_tesseract_version()
                print(f"DEBUG: Tesseract version: {version}")
            except Exception as e:
                print(f"DEBUG: Could not get Tesseract version: {e}")

            # Use pytesseract to extract text
            # PSM 11: Sparse text, find as much text as possible with no particular order
            # This works better for game UIs where text is scattered
            print(f"DEBUG: Running OCR on image size {image.size}, mode {image.mode}")

            # Try multiple PSM modes to find the best one
            configs = [
                '--psm 11 --oem 3',  # Sparse text, LSTM OCR Engine
                '--psm 6 --oem 3',   # Uniform block, LSTM
                '--psm 3 --oem 3',   # Fully automatic page segmentation
            ]

            best_text = ""
            for config in configs:
                try:
                    text = pytesseract.image_to_string(image, config=config)
                    if len(text.strip()) > len(best_text.strip()):
                        best_text = text
                        print(f"DEBUG: Config '{config}' found {len(text.strip())} chars")
                except:
                    continue

            text = best_text
            print(f"DEBUG: OCR returned {len(text)} characters total")
            print(f"DEBUG: Raw OCR output: {repr(text[:300])}")  # First 300 chars
            return text
        except Exception as e:
            print(f"OCR Error: {e}")
            import traceback
            traceback.print_exc()
            return ""

    def extract_lines(self, image: Image.Image, preprocess: bool = True, debug_path: str = None) -> List[str]:
        """
        Extract text and return as list of lines.

        Args:
            image: PIL Image to extract text from
            preprocess: Whether to preprocess the image
            debug_path: Optional path to save preprocessed image for debugging

        Returns:
            List of text lines
        """
        text = self.extract_text(image, preprocess, debug_path)

        # Split by newlines and filter empty lines
        lines = [line.strip() for line in text.split('\n') if line.strip()]

        return lines

    def extract_table_data(self, image: Image.Image, preprocess: bool = True, debug_path: str = None) -> List[dict]:
        """
        Extract text with position data to understand column structure.
        Optimized for Eve Online overview table.

        Args:
            image: PIL Image to extract text from
            preprocess: Whether to preprocess the image
            debug_path: Optional path to save preprocessed image for debugging

        Returns:
            List of dictionaries with 'text', 'left', 'top', 'width', 'height'
        """
        if preprocess:
            image = self.preprocess_image(image)

            # Save preprocessed image for debugging (overwrite previous)
            if debug_path:
                import os
                debug_dir = os.path.dirname(debug_path)
                preprocessed_path = os.path.join(debug_dir, "latest_capture_preprocessed.png")
                image.save(preprocessed_path)
                print(f"DEBUG: Saved preprocessed image to {preprocessed_path}")

        try:
            # Use image_to_data to get bounding boxes for each word
            data = pytesseract.image_to_data(image, config='--psm 6 --oem 3', output_type=pytesseract.Output.DICT)

            # Filter out empty detections
            words = []
            n_boxes = len(data['text'])
            for i in range(n_boxes):
                text = data['text'][i].strip()
                conf = int(data['conf'][i])

                # Only keep words with decent confidence
                if text and conf > 30:
                    words.append({
                        'text': text,
                        'left': data['left'][i],
                        'top': data['top'][i],
                        'width': data['width'][i],
                        'height': data['height'][i],
                        'conf': conf
                    })

            print(f"DEBUG: Extracted {len(words)} words with positions")
            return words

        except Exception as e:
            print(f"OCR table extraction error: {e}")
            import traceback
            traceback.print_exc()
            return []
