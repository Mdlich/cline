#!/usr/bin/env python3

import subprocess
import json
import sys
import os

def test_harmony_bridge_direct():
    """Test the harmony bridge directly with debug output."""
    
    # Model output WITHOUT <|constrain|> token - EXACT from user's screenshot  
    model_output_wrong = """<|start|>assistant<|channel|>commentary to=functions.ask_followup_question json<|message|>{"question":"What programming language and platform would you like to use for the simple tanks game? For example, JavaScript/HTML5 for a web browser, Python with Pygame for a desktop app, or another language of your choice. Also, do you have any specific features or constraints in mind (e.g., number of tanks, controls, graphics, physics, target platform, existing assets)?","options":["JavaScript/HTML5 (web browser)","Python with Pygame (desktop)","Other (please specify)"]}"""
    
    print("=== Testing Harmony Bridge Direct ===")
    print(f"Input: {model_output_wrong}")
    print()
    
    bridge_path = os.path.join('src', 'api', 'transform', 'harmony', 'harmony_bridge.py')
    
    input_data = {
        "command": "extract_tool_calls",
        "data": {"response": model_output_wrong}  # Changed from "response_text" to "response"
    }
    
    print("Input JSON:")
    print(json.dumps(input_data, indent=2))
    print()
    
    result = subprocess.run(
        [sys.executable, bridge_path],
        input=json.dumps(input_data),
        text=True,
        capture_output=True
    )
    
    print("Return code:", result.returncode)
    print("STDOUT:")
    print(result.stdout)
    print("STDERR:")
    print(result.stderr)

if __name__ == "__main__":
    test_harmony_bridge_direct()
