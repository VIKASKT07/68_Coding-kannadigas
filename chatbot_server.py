from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# Configure Gemini AI
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    print("GEMINI_API_KEY is not set. Please set the environment variable.")
    raise ValueError("GEMINI_API_KEY environment variable not set.")
else:
    print(f"GEMINI_API_KEY successfully loaded.")
genai.configure(api_key=GEMINI_API_KEY)

# List available models and print them
for m in genai.list_models():
    print(f"Model Name: {m.name}, Supported Methods: {m.supported_generation_methods}")

# Initialize the model
model = genai.GenerativeModel('gemini-1.5-flash-latest')

# System prompt for 3D models and gesture control specialization
SYSTEM_PROMPT = """
You are a specialized AI assistant expert in 3D models, gesture control systems, and their applications. 
Your expertise covers:

1. 3D MODEL EXPERTISE:
   - 3D modeling techniques and software (Blender, Maya, 3ds Max, etc.)
   - Model optimization and compression
   - Texture mapping and materials
   - Animation and rigging
   - File formats (OBJ, FBX, GLTF, etc.)
   - Real-time rendering techniques

2. GESTURE CONTROL SYSTEMS:
   - Computer vision for gesture recognition
   - Machine learning models for gesture classification
   - Hand tracking and pose estimation
   - Sensor technologies (cameras, depth sensors, IMUs)
   - Signal processing for gesture data
   - Real-time gesture processing pipelines

3. APPLICATIONS IN VARIOUS FIELDS:
   - Healthcare: Surgical simulation, rehabilitation, medical training
   - Education: Interactive learning, virtual laboratories
   - Entertainment: Gaming, VR/AR experiences, interactive media
   - Industrial: Manufacturing training, product design, quality control
   - Architecture: Building visualization, design reviews
   - Automotive: Design visualization, user interface testing
   - Research: Scientific visualization, data exploration
   - Retail: Virtual try-ons, product visualization
   - Military/Defense: Training simulations, tactical planning

Always provide detailed, technical explanations while being accessible. Include practical examples, 
current trends, and future possibilities in your responses.
"""

@app.route('/')
def home():
    return render_template_string("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>3D Gesture Control AI Assistant</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
        }
        
        .header {
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            padding: 1rem;
            text-align: center;
            border-bottom: 1px solid rgba(255, 255, 255, 0.2);
        }
        
        .header h1 {
            color: white;
            font-size: 2rem;
            margin-bottom: 0.5rem;
        }
        
        .header p {
            color: rgba(255, 255, 255, 0.8);
        }
        
        .chat-container {
            flex: 1;
            max-width: 800px;
            margin: 2rem auto;
            padding: 0 1rem;
            width: 100%;
        }
        
        .chat-box {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 1.5rem;
            margin-bottom: 1rem;
            max-height: 60vh;
            overflow-y: auto;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        }
        
        .message {
            margin-bottom: 1rem;
            padding: 1rem;
            border-radius: 10px;
        }
        
        .user-message {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            margin-left: 2rem;
        }
        
        .ai-message {
            background: #f8f9fa;
            border: 1px solid #e9ecef;
            margin-right: 2rem;
        }
        
        .input-container {
            display: flex;
            gap: 1rem;
            margin-bottom: 1rem;
        }
        
        .message-input {
            flex: 1;
            padding: 1rem;
            border: none;
            border-radius: 25px;
            background: rgba(255, 255, 255, 0.9);
            font-size: 1rem;
            outline: none;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        }
        
        .send-button {
            padding: 1rem 2rem;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            border: none;
            border-radius: 25px;
            cursor: pointer;
            font-weight: bold;
            transition: transform 0.2s;
        }
        
        .send-button:hover {
            transform: scale(1.05);
        }
        
        .loading {
            display: none;
            text-align: center;
            color: #667eea;
            font-style: italic;
        }
        
        .examples {
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            padding: 1.5rem;
            border-radius: 15px;
            margin-bottom: 1rem;
        }
        
        .examples h3 {
            color: white;
            margin-bottom: 1rem;
        }
        
        .example-btn {
            background: rgba(255, 255, 255, 0.2);
            color: white;
            border: none;
            padding: 0.5rem 1rem;
            border-radius: 20px;
            margin: 0.25rem;
            cursor: pointer;
            font-size: 0.9rem;
            transition: background 0.3s;
        }
        
        .example-btn:hover {
            background: rgba(255, 255, 255, 0.3);
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🤖 3D Gesture Control AI Assistant</h1>
        <p>Specialized in 3D models, gesture control systems, and their applications</p>
    </div>
    
    <div class="chat-container">
        <div class="examples">
            <h3>💡 Example Questions:</h3>
            <button class="example-btn" onclick="askExample('What are the latest techniques in 3D model optimization for real-time rendering?')">3D Model Optimization</button>
            <button class="example-btn" onclick="askExample('How do gesture control systems work in VR applications?')">Gesture Control in VR</button>
            <button class="example-btn" onclick="askExample('What are the applications of gesture-controlled 3D visualization in healthcare?')">Healthcare Applications</button>
            <button class="example-btn" onclick="askExample('Explain hand tracking technologies used in modern gesture recognition')">Hand Tracking Tech</button>
            <button class="example-btn" onclick="askExample('How is gesture-controlled 3D modeling used in automotive design?')">Automotive Design</button>
        </div>
        
        <div class="chat-box" id="chatBox">
            <div class="message ai-message">
                <strong>AI Assistant:</strong><br>
                Hello! I'm your specialized AI assistant for 3D models and gesture control systems. I can help you with:
                <ul style="margin-top: 10px; margin-left: 20px;">
                    <li>3D modeling techniques and optimization</li>
                    <li>Gesture recognition and control systems</li>
                    <li>Applications in healthcare, education, gaming, and more</li>
                    <li>Technical implementation details</li>
                    <li>Current trends and future possibilities</li>
                </ul>
                What would you like to know?
            </div>
        </div>
        
        <div class="input-container">
            <input type="text" class="message-input" id="messageInput" placeholder="Ask about 3D models, gesture control, or their applications..." onkeypress="handleKeyPress(event)">
            <button class="send-button" onclick="sendMessage()">Send</button>
        </div>
        
        <div class="loading" id="loading">AI is thinking...</div>
    </div>

    <script>
        function handleKeyPress(event) {
            if (event.key === 'Enter') {
                sendMessage();
            }
        }
        
        function askExample(question) {
            document.getElementById('messageInput').value = question;
            sendMessage();
        }
        
        async function sendMessage() {
            const input = document.getElementById('messageInput');
            const chatBox = document.getElementById('chatBox');
            const loading = document.getElementById('loading');
            
            const message = input.value.trim();
            if (!message) return;
            
            // Add user message to chat
            const userMessage = document.createElement('div');
            userMessage.className = 'message user-message';
            userMessage.innerHTML = `<strong>You:</strong><br>${message}`;
            chatBox.appendChild(userMessage);
            
            input.value = '';
            loading.style.display = 'block';
            chatBox.scrollTop = chatBox.scrollHeight;
            
            try {
                const response = await fetch('http://localhost:5173/chat', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ message: message })
                });
                
                const data = await response.json();
                
                // Add AI response to chat
                const aiMessage = document.createElement('div');
                aiMessage.className = 'message ai-message';
                aiMessage.innerHTML = `<strong>AI Assistant:</strong><br>${data.response.replace(/\\n/g, '<br>')}`;
                chatBox.appendChild(aiMessage);
                
            } catch (error) {
                const errorMessage = document.createElement('div');
                errorMessage.className = 'message ai-message';
                errorMessage.innerHTML = `<strong>AI Assistant:</strong><br>Sorry, I encountered an error. Please make sure the Gemini API key is configured correctly.`;
                chatBox.appendChild(errorMessage);
            }
            
            loading.style.display = 'none';
            chatBox.scrollTop = chatBox.scrollHeight;
        }
    </script>
</body>
</html>
    """)

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message', '')
        
        if not user_message:
            return jsonify({'error': 'No message provided'}), 400
        
        # Combine system prompt with user message
        full_prompt = f"{SYSTEM_PROMPT}\n\nUser Question: {user_message}"
        
        # Generate response using Gemini
        response = model.generate_content(full_prompt)
        
        return jsonify({'response': response.text})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 Starting 3D Gesture Control AI Assistant...")
    print("📡 Server will be available at: http://localhost:5173")
    print("🤖 Make sure to set your Gemini API key in the code!")
    print("=" * 50)
    app.run(debug=True, port=5001, host='0.0.0.0')