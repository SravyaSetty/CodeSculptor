from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv
from groq import Groq
from pathlib import Path
from algorithm_visualizer import detect_algorithm_type, generate_visualization_steps, generate_algorithm_pseudocode
from input_parser import InputParser
from advanced_visualizer import AdvancedVisualizer

# Load .env from the backend directory - FORCE OVERRIDE
env_path = Path(__file__).parent / '.env'
print(f"📁 Loading .env from: {env_path}")
print(f"📁 .env file exists: {env_path.exists()}")
load_dotenv(dotenv_path=env_path, override=True)

app = Flask(__name__)
CORS(app)

# Configure Groq API (Free AI with generous limits)
api_key = os.getenv('GROQ_API_KEY')
print(f"🔑 Groq API Key loaded: {api_key[:20] if api_key else 'NOT FOUND'}...")

if api_key and api_key != 'your-groq-api-key-here':
    try:
        client = Groq(api_key=api_key)
        print("✅ Groq API configured successfully")
    except Exception as e:
        print(f"⚠️ Failed to initialize Groq: {e}")
        client = None
else:
    client = None
    print("⚠️ No Groq API key - will use algorithm-specific pseudocode")

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "healthy",
        "message": "CodeSculptor API is running"
    })

@app.route('/api/convert', methods=['POST'])
def convert_to_pseudocode():
    try:
        data = request.get_json()
        natural_language = data.get('text', '')
        
        if not natural_language:
            return jsonify({
                "success": False,
                "error": "No input text provided"
            }), 400
        
        # Create prompt for AI - Optimized for clarity and efficiency
        prompt = f"""Convert the following natural language description into OPTIMIZED, structured pseudocode.

CRITICAL RULES:
1. Generate the MOST EFFICIENT algorithm for the task
2. Use clear, readable pseudocode syntax with proper indentation
3. Include START and END markers
4. DO NOT include any comments (no // or /* */ style comments)
5. Number each step (1., 2., 3., etc.)
6. Use standard constructs: IF-THEN-ELSE, FOR, WHILE, RETURN, etc.
7. Keep it concise, optimized, and educational
8. Focus on the ACTUAL algorithm being described, not generic templates

Natural Language Input:
{natural_language}

Generate OPTIMIZED pseudocode with line numbers only - no comments, no explanations."""

        # Try to call Groq API
        try:
            if client:
                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {"role": "system", "content": "You are an expert programming educator who converts natural language into clear, educational pseudocode."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    max_tokens=1000
                )
                pseudocode = response.choices[0].message.content
                demo_mode = False
            else:
                raise Exception("Groq API not configured")
            
        except Exception as api_error:
            # Fallback to algorithm-specific pseudocode if API fails
            import traceback
            print(f"⚠️ Gemini API Error: {str(api_error)}")
            print(f"⚠️ Error type: {type(api_error).__name__}")
            print(f"⚠️ Full traceback:")
            traceback.print_exc()
            print(f"🎭 Generating algorithm-specific pseudocode instead")
            demo_mode = True
            
            # Detect algorithm and generate appropriate pseudocode
            algo_type = detect_algorithm_type(natural_language)
            pseudocode = generate_algorithm_pseudocode(algo_type, natural_language)
        
        # Parse pseudocode into steps for animation
        lines = pseudocode.strip().split('\n')
        steps = []
        
        for i, line in enumerate(lines):
            if line.strip():
                steps.append({
                    "line_number": i + 1,
                    "content": line,
                    "type": detect_line_type(line)
                })
        
        # Detect algorithm type
        algo_type = detect_algorithm_type(natural_language)
        
        # Parse user input data
        input_data = InputParser.parse_input(natural_language, algo_type)
        
        # Generate advanced visualization with actual user data
        visualization = AdvancedVisualizer.generate_visualization(algo_type, input_data, natural_language)
        
        return jsonify({
            "success": True,
            "pseudocode": pseudocode,
            "steps": steps,
            "visualization": visualization,
            "input": natural_language,
            "input_data": input_data,
            "demo_mode": demo_mode
        })
    
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"ERROR in /api/convert: {str(e)}")
        print(f"Full traceback:\n{error_details}")
        return jsonify({
            "success": False,
            "error": str(e),
            "details": error_details
        }), 500

def generate_demo_pseudocode(user_input):
    """Generate demo pseudocode when OpenAI API is unavailable"""
    return f"""START
// Demo Mode - Sample Pseudocode for: {user_input[:50]}...
// (OpenAI API unavailable - showing example output)

1. DECLARE variables needed for the algorithm
2. INPUT: Get required data from user
3. PROCESS: 
   IF condition is met THEN
       Perform main operation
       Calculate result
   ELSE
       Handle alternative case
   END IF
4. FOR each item in collection DO
       Process item
       Update counters
   END FOR
5. OUTPUT: Display results to user
6. RETURN final value

END

Note: This is demo pseudocode. Add OpenAI credits to get AI-generated results."""

def detect_line_type(line):
    """Detect the type of pseudocode line for animation purposes"""
    line_lower = line.lower().strip()
    
    if 'start' in line_lower or 'begin' in line_lower:
        return 'start'
    elif 'end' in line_lower:
        return 'end'
    elif 'if' in line_lower:
        return 'condition'
    elif 'else' in line_lower:
        return 'condition'
    elif 'for' in line_lower or 'while' in line_lower:
        return 'loop'
    elif 'input' in line_lower or 'read' in line_lower:
        return 'input'
    elif 'output' in line_lower or 'print' in line_lower or 'display' in line_lower:
        return 'output'
    elif '=' in line or '<-' in line:
        return 'assignment'
    elif '//' in line or '#' in line:
        return 'comment'
    else:
        return 'statement'

if __name__ == '__main__':
    app.run(debug=True, port=5000, host='0.0.0.0')