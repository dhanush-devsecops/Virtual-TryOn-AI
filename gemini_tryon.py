"""
Google Gemini AI Driven Virtual Try-On Module.
Pulls credentials from your local environment file and runs image-to-image generation.
"""
import pillow_avif  # MUST BE AT THE ABSOLUTE TOP to ensure decoder mapping hooks stay registered
import os
import base64
from PIL import Image
from google import genai
from google.genai import types

# Automatically reads GEMINI_API_KEY from your loaded .env file
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL_NAME = "gemini-3.1-flash-image"


def fix_path_mismatch(original_path: str) -> str:
    """Removes 'backend/' if the web application prepends it incorrectly."""
    cleaned_path = original_path
    if "backend/catalogue" in original_path:
        cleaned_path = original_path.replace("backend/catalogue", "catalogue")
    return cleaned_path


def build_jewellery_prompt(jewellery_type: str, jewellery_description: str, which_photo: str) -> str:
    placement = "around the neck, draped naturally over the chest skin"
    if "hand" in which_photo.lower():
        placement = "wrapped naturally around the wrist or fingers of the hand"

    return (
        f"You are an expert fashion image editing tool. Analyze the provided user photo and the product item. "
        f"Generate an edited version of the user photo where they are realistically wearing the {jewellery_description} "
        f"({jewellery_type}) fitted exactly {placement}. Preserve the person's face, clothing layer contours, background, "
        f"and lighting completely. Render the metallic silver texture with natural shadows. Output ONLY the new image file data."
    )


def build_clothing_prompt(clothing_type: str, clothing_description: str) -> str:
    return f"Modify the person in the photo to wear the clothing item: {clothing_description}."


def generate_tryon_image(user_photo_path: str, product_image_path: str, prompt: str, output_path: str) -> str:
    """
    Passes local files straight to the official Google Gemini Vision Engine
    and writes out the raw returned image payload bytes.
    """
    if not GEMINI_API_KEY:
        raise ValueError("Missing GEMINI_API_KEY environment variable. Make sure your .env file is loaded correctly.")

    print("Loading assets and initiating Google Gemini Multimodal Image Generation...")
    
    corrected_user_path = fix_path_mismatch(user_photo_path)
    corrected_product_path = fix_path_mismatch(product_image_path)

    try:
        # Initialize the official Client
        client = genai.Client(api_key=GEMINI_API_KEY)

        # Open local image pointers as Pillow objects for the content payload
        user_img = Image.open(corrected_user_path)
        product_img = Image.open(corrected_product_path)

        # Request generation using the specialized flash image modality model
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[prompt, user_img, product_img],
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE"]
            )
        )

        image_bytes = None
        
        # Walk correctly into the candidate tree used by google-genai response wrappers
        if response.candidates and response.candidates[0].content and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if part.inline_data and part.inline_data.data:
                    # Capture binary format or decode strings if packaged as base64 strings
                    if isinstance(part.inline_data.data, bytes):
                        image_bytes = part.inline_data.data
                    else:
                        image_bytes = base64.b64decode(part.inline_data.data)
                    break

        if not image_bytes:
            raise RuntimeError("Gemini processed the query but did not return image parts inside the response candidate list.")

        # Save binary block directly to the outputs folder
        with open(output_path, "wb") as f:
            f.write(image_bytes)

        print(f"Success! Native Gemini virtual try-on saved to: {output_path}")
        return output_path

    except Exception as e:
        print(f"!!! GEMINI TRANSFORMATION ERROR !!!: {e}")
        raise e