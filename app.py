import pillow_avif  # MUST BE AT THE ABSOLUTE TOP to decode AVIF user uploads
import os
import uuid
import traceback
import threading  # Added for seamless background execution
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# Load variables right at the absolute top before any internal logic executes
from dotenv import load_dotenv
load_dotenv()

from catalogue import JEWELLERY_CATALOGUE, CLOTHING_CATALOGUE, find_item
from gemini_tryon import build_jewellery_prompt, build_clothing_prompt, generate_tryon_image
from video_gen import generate_tryon_video

# Setup explicit path definitions
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOADS_DIR = os.path.join(ROOT_DIR, "uploads")
OUTPUTS_DIR = os.path.join(ROOT_DIR, "outputs")
CATALOGUE_DIR = os.path.join(ROOT_DIR, "catalogue")

os.makedirs(UPLOADS_DIR, exist_ok=True)
os.makedirs(OUTPUTS_DIR, exist_ok=True)
os.makedirs(CATALOGUE_DIR, exist_ok=True)

app = Flask(__name__)
CORS(app)

ALLOWED_EXT = {"png", "jpg", "jpeg", "webp", "avif"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT

def save_upload(file_storage, prefix):
    ext = file_storage.filename.rsplit(".", 1)[1].lower()
    fname = f"{prefix}_{uuid.uuid4().hex}.{ext}"
    path = os.path.join(UPLOADS_DIR, fname)
    file_storage.save(path)
    return path, fname

def find_file_globally(filename):
    """
    Scans the current directory, parent directory, and grandparent directory
    to pinpoint the layout assets regardless of shell environment setup.
    """
    search_paths = [
        ROOT_DIR,                                      # /vton/backend/
        os.path.dirname(ROOT_DIR),                    # /vton/
        os.path.dirname(os.path.dirname(ROOT_DIR)),   # /vton-project/
        os.getcwd()                                    # Current terminal shell root
    ]
    for path in search_paths:
        target = os.path.join(path, filename)
        if os.path.exists(target):
            return path
    return None

def resolve_product_path(relative_item_path):
    """
    Fallback resolver checking both local backend relative paths and 
    project root layout folders to guarantee asset availability.
    """
    test_path = os.path.join(ROOT_DIR, relative_item_path)
    if os.path.exists(test_path):
        return test_path
        
    parent_dir = os.path.dirname(ROOT_DIR)
    fallback_path = os.path.join(parent_dir, relative_item_path)
    if os.path.exists(fallback_path):
        return fallback_path
        
    return test_path

# ---------------------------------------------------------------------------
# Static asset routing endpoints (Defensive Resolution)
# ---------------------------------------------------------------------------

@app.route("/")
def serve_index():
    found_dir = find_file_globally("index.html")
    if found_dir:
        return send_from_directory(found_dir, "index.html")
    
    return jsonify({
        "error": "Frontend UI file 'index.html' could not be located by the background crawler.",
        "scanned_locations": [ROOT_DIR, os.path.dirname(ROOT_DIR), os.getcwd()],
        "remediation": "Please make sure your frontend file is named exactly 'index.html' and placed in your main project directory."
    }), 404

@app.route("/app.js")
def serve_js():
    found_dir = find_file_globally("app.js")
    if found_dir:
        return send_from_directory(found_dir, "app.js")
    return send_from_directory(ROOT_DIR, "app.js")

@app.route("/uploads/<path:filename>")
def serve_upload_file(filename):
    return send_from_directory(UPLOADS_DIR, filename)

@app.route("/outputs/<path:filename>")
def serve_output(filename):
    return send_from_directory(OUTPUTS_DIR, filename)

@app.route("/catalogue/<path:subpath>")
def serve_catalogue(subpath):
    if os.path.exists(os.path.join(CATALOGUE_DIR, subpath)):
        return send_from_directory(CATALOGUE_DIR, subpath)
    
    parent_catalogue = os.path.join(os.path.dirname(ROOT_DIR), "catalogue")
    return send_from_directory(parent_catalogue, subpath)

@app.route("/api/jewellery", methods=["GET"])
def get_jewellery_catalogue():
    return jsonify(JEWELLERY_CATALOGUE)

@app.route("/api/clothing", methods=["GET"])
def get_clothing_catalogue():
    return jsonify(CLOTHING_CATALOGUE)

# ---------------------------------------------------------------------------
# Core Try-On Routing APIs
# ---------------------------------------------------------------------------

@app.route("/api/tryon/jewellery", methods=["POST"])
def tryon_jewellery():
    try:
        item_id = request.form.get("item_id")
        item = find_item(JEWELLERY_CATALOGUE, item_id)
        if not item:
            return jsonify({"error": f"Unknown jewellery item_id: {item_id}"}), 400

        jewellery_type = item["type"]
        needs_hand = jewellery_type in ("ring", "bracelet")
        needs_face = jewellery_type in ("necklace", "earring")

        face_file = request.files.get("face_photo")
        hand_file = request.files.get("hand_photo")

        if needs_hand and not hand_file:
            return jsonify({"error": f"A hand photo is required for {jewellery_type} try-on"}), 400
        if needs_face and not face_file:
            return jsonify({"error": f"A face photo is required for {jewellery_type} try-on"}), 400

        if needs_hand:
            user_photo_path, _ = save_upload(hand_file, "hand")
            which_photo = "a photo of the user's hand"
        else:
            user_photo_path, _ = save_upload(face_file, "face")
            which_photo = "a photo of the user's face/upper body"

        product_image_path = resolve_product_path(item["image"])
        prompt = build_jewellery_prompt(jewellery_type, item["description"], which_photo)

        result_id = uuid.uuid4().hex
        output_image_path = os.path.join(OUTPUTS_DIR, f"tryon_{result_id}.png")
        output_video_path = os.path.join(OUTPUTS_DIR, f"tryon_{result_id}.mp4")

        # Generate try-on image immediately
        generate_tryon_image(user_photo_path, product_image_path, prompt, output_image_path)
        
        # Spin off video generation to run quietly in a background thread 
        threading.Thread(
            target=generate_tryon_video, 
            args=(output_image_path, output_video_path),
            daemon=True
        ).start()

        # Instantly deliver the completed picture back to the browser interface!
        response = {
            "item": item,
            "prompt_used": prompt,
            "image_url": f"/outputs/{os.path.basename(output_image_path)}",
            "video_url": f"/outputs/{os.path.basename(output_video_path)}",
            "video_source": "gemini",
        }
        return jsonify(response)

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route("/api/tryon/clothing", methods=["POST"])
def tryon_clothing():
    try:
        item_id = request.form.get("item_id")
        item = find_item(CLOTHING_CATALOGUE, item_id)
        if not item:
            return jsonify({"error": f"Unknown clothing item_id: {item_id}"}), 400

        body_file = request.files.get("body_photo")
        if not body_file:
            return jsonify({"error": "A full-body photo is required for clothing try-on"}), 400

        user_photo_path, _ = save_upload(body_file, "body")
        
        product_image_path = resolve_product_path(item["image"])
        prompt = build_clothing_prompt(item["type"], item["description"])

        result_id = uuid.uuid4().hex
        output_image_path = os.path.join(OUTPUTS_DIR, f"tryon_{result_id}.png")
        output_video_path = os.path.join(OUTPUTS_DIR, f"tryon_{result_id}.mp4")

        # Generate try-on image immediately
        generate_tryon_image(user_photo_path, product_image_path, prompt, output_image_path)
        
        # Spin off video generation to run quietly in a background thread
        threading.Thread(
            target=generate_tryon_video, 
            args=(output_image_path, output_video_path),
            daemon=True
        ).start()

        # Instatically deliver the completed picture back to the browser interface!
        response = {
            "item": item,
            "prompt_used": prompt,
            "image_url": f"/outputs/{os.path.basename(output_image_path)}",
            "video_url": f"/outputs/{os.path.basename(output_video_path)}",
            "video_source": "gemini",
        }
        return jsonify(response)

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "gemini_key_set": bool(os.environ.get("GEMINI_API_KEY"))})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)