"""
Google Gemini & Veo Driven Virtual Try-On Video Generation Module.
Animates the successfully generated try-on image using Google's native Veo video generation pipeline.
"""
import os
import time
from google import genai
from google.genai import types

# Automatically reads GEMINI_API_KEY from your loaded .env file
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
# Using the stable native video generation preview engine optimized for speed
VEO_MODEL = "veo-3.1-fast-generate-preview"

def generate_tryon_video(image_path: str, output_video_path: str) -> dict:
    """
    Takes the generated try-on image, prompts the dedicated Veo video model,
    and polls the operation until a snappy video file is saved.
    """
    result = {"path": None, "source": "veo"}
    
    if not GEMINI_API_KEY:
        print("Warning: GEMINI_API_KEY not found. Skipping video generation step.")
        return result

    if not os.path.exists(image_path):
        print(f"Error: Target image path {image_path} does not exist. Cannot generate video.")
        return result

    print(f"Initiating Native Veo Video Generation (Target: 5 Seconds) for asset: {image_path}...")

    try:
        # Initialize the official GenAI Client
        client = genai.Client(api_key=GEMINI_API_KEY)

        # Upload the generated try-on picture to Google's Files API so Veo can read it as a structural reference
        print("Uploading source image to GenAI Files API...")
        uploaded_file = client.files.upload(file=image_path)

        # Explicitly prompt Veo to create a short cinematic turnaround based on our uploaded file reference
        prompt = (
            "A smooth, high-quality 5-second cinematic video clip showing a subtle camera pan "
            "around the subject in this image. The clothing/jewellery item must remain identical and "
            "move naturally with the person under consistent realistic lighting."
        )

        # Launch the asynchronous video generation operation
        operation = client.models.generate_videos(
            model=VEO_MODEL,
            prompt=prompt,
            config=types.GenerateVideosConfig(
                person_generation="allow_adult",
                aspect_ratio="16:9",
                duration_seconds=5
            ),
            # Pass the uploaded file as the structural image context reference
            image=uploaded_file
        )

        # Poll the background operation until Google servers finish compiling the video
        print("Waiting for Veo video pipeline compilation to finish...")
        while not operation.done:
            time.sleep(5)
            operation = client.operations.get(operation)

        # Save the video asset using the SDK's native handler
        if operation.result and operation.result.generated_videos:
            current_video = operation.result.generated_videos[0]
            
            print(f"Downloading and saving completed video file...")
            # Use the SDK's built-in save functionality to directly write the video reference object to our outputs path
            current_video.video.save(output_video_path)

            print(f"Success! Native Veo 5-second video try-on saved to: {output_video_path}")
            result["path"] = output_video_path
            
            # Clean up the cloud storage reference file to stay organized
            client.files.delete(name=uploaded_file.name)
            return result
        else:
            print("Veo operation completed but returned no video outputs.")
            return result

    except Exception as e:
        print(f"!!! VEO VIDEO GENERATION ERROR !!!: {e}")
        return result