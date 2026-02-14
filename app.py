import os
import cv2
import numpy as np
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from groq import Groq
from PIL import Image

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configuration
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
GROQ_API_KEY = os.getenv("GROQ_API_KEY") # Make sure your .env uses this variable name

# Initialize Groq Client
client = Groq(api_key=GROQ_API_KEY)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def detect_skin_tone(image_stream):
    """
    Analyzes the center of the image to estimate skin tone category.
    (Simplified version for demonstration)
    """
    # Convert string data to numpy array
    file_bytes = np.frombuffer(image_stream.read(), np.uint8)
    img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
    
    # Calculate average color of the center of the image (simulating face area)
    height, width, _ = img.shape
    center_y, center_x = height // 2, width // 2
    crop = img[center_y-50:center_y+50, center_x-50:center_x+50]
    
    if crop.size == 0:
        avg_color_per_row = np.average(img, axis=0)
        avg_color = np.average(avg_color_per_row, axis=0)
    else:
        avg_color_per_row = np.average(crop, axis=0)
        avg_color = np.average(avg_color_per_row, axis=0)

    # Convert BGR to RGB
    b, g, r = avg_color
    
    # Simple heuristic for skin tone categories (This can be refined)
    # Higher RGB values generally indicate fairer skin
    intensity = (r + g + b) / 3
    
    if intensity > 210:
        return "Fair", (int(r), int(g), int(b))
    elif intensity > 170:
        return "Medium", (int(r), int(g), int(b))
    elif intensity > 120:
        return "Olive", (int(r), int(g), int(b))
    else:
        return "Deep", (int(r), int(g), int(b))

def get_fashion_recommendations(skin_tone, gender):
    """
    Sends a prompt to Groq (LLaMA 3.3) for styling advice.
    """
    prompt = f"""
    Act as a professional fashion stylist. 
    User Profile:
    - Gender: {gender}
    - Skin Tone: {skin_tone}

    Provide a response strictly in VALID JSON format. Do not add any conversational text outside the JSON.
    Structure:
    {{
      "color_palette": {{ "Primary": [], "Secondary": [], "Avoid": [] }},
      "outfit_ideas": [ {{ "name": "", "description": "" }} ],
      "accessories": {{ "Jewelry": [], "Shoes": [] }},
      "styling_tip": ""
    }}
    """

    chat_completion = client.chat.completions.create(
        messages=[
            {"role": "system", "content": "You are a helpful fashion styling AI assistant."},
            {"role": "user", "content": prompt}
        ],
        model="llama-3.3-70b-versatile",
        temperature=0.7,
        max_tokens=1200,
    )

    return chat_completion.choices[0].message.content

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    gender = request.form.get('gender', 'Neutral')
    
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
        
    if file and allowed_file(file.filename):
        try:
            # 1. Detect Skin Tone
            tone_category, rgb_values = detect_skin_tone(file.stream)
            
            # 2. Get AI Recommendations
            ai_response = get_fashion_recommendations(tone_category, gender)
            
            return jsonify({
                'success': True,
                'skin_tone': tone_category,
                'rgb': rgb_values,
                'recommendations': ai_response
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500
            
    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_message = data.get('message')
    context = data.get('context', {}) # Contains skin_tone, gender from the frontend
    
    skin_tone = context.get('skinTone', 'unknown')
    gender = context.get('gender', 'unknown')
    
    system_instruction = f"""You are Style AI, an expert fashion consultant.
    The user is {gender} with a {skin_tone} skin tone.
    
    Your goal is to answer fashion questions, give styling tips, and explain color theory.
    Keep answers concise (under 3 sentences) unless asked for details.
    Be trendy, polite, and encouraging.
    """

    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_message}
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.7,
            max_tokens=200,
        )
        
        reply = chat_completion.choices[0].message.content
        return jsonify({'reply': reply})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)