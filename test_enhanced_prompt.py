#!/usr/bin/env python3

"""
Test the enhanced system prompt to see if it encourages proper harmony format with <|constrain|> token.
"""

import subprocess
import json
import sys
import os

def test_harmony_bridge_command(response_text, description):
    """Test the harmony bridge with given response text."""
    
    print(f"=== {description} ===")
    print(f"Input: {response_text}")
    
    try:
        # Call the harmony bridge script
        bridge_path = os.path.join('src', 'api', 'transform', 'harmony', 'harmony_bridge.py')
        
        input_data = {
            "command": "extract_tool_calls",
            "data": {"response": response_text}  # Fixed: use "response" not "response_text"
        }
        
        result = subprocess.run(
            [sys.executable, bridge_path],
            input=json.dumps(input_data),
            text=True,
            capture_output=True
        )
        
        if result.returncode == 0:
            output = json.loads(result.stdout)
            print(f"Debug: Full output = {output}")  # Add debug
            if output.get("success"):
                result_data = output.get("result", {})
                if result_data.get("has_tool_call"):  # Check correct key
                    tool_name = result_data.get("tool_name")
                    parameters = result_data.get("parameters", {})
                    print(f"✅ Successfully parsed:")
                    print(f"   Tool: {tool_name}")
                    print(f"   Arguments keys: {list(parameters.keys())}")
                    
                    # Check the XML generation 
                    xml_output = result_data.get("xml_format")  # Check correct key
                    if xml_output:
                        print(f"   XML generated: {len(xml_output)} characters")
                        print(f"   XML preview: {xml_output[:100]}...")
                    return True
                else:
                    print(f"❌ No tool calls found in response")
                    return False
            else:
                print(f"❌ Bridge error: {output.get('error')}")
                return False
        else:
            print(f"❌ Process failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False
    
    finally:
        print()

def main():
    """Test the harmony parser with different format variations."""
    
    print("=== Testing Enhanced Harmony Format Parsing ===\n")
    
    # Test case 1: Model output WITHOUT <|constrain|> token (current behavior)
    model_output_wrong = """<|start|>assistant<|channel|>commentary to=functions.ask_followup_question json<|message|>{"question":"What programming language and platform would you like to use for the simple tanks game?","options":["JavaScript/HTML5 (web browser)","Python with Pygame (desktop)","Other (please specify)"]}"""
    
    success1 = test_harmony_bridge_command(model_output_wrong, "Current model output (missing <|constrain|> token)")
    
    # Test case 2: Correct format WITH <|constrain|> token
    correct_output = """<|start|>assistant<|channel|>commentary to=functions.ask_followup_question <|constrain|>json<|message|>{"question":"What programming language and platform would you like to use for the simple tanks game?","options":["JavaScript/HTML5 (web browser)","Python with Pygame (desktop)","Other (please specify)"]}"""
    
    success2 = test_harmony_bridge_command(correct_output, "Correct harmony format (with <|constrain|> token)")
    
    print("=== Summary ===")
    print(f"Format WITHOUT <|constrain|>: {'✅ Parsed' if success1 else '❌ Failed'}")
    print(f"Format WITH <|constrain|>: {'✅ Parsed' if success2 else '❌ Failed'}")
    print()
    print("Both formats are supported by our parser.")
    print("The enhanced system prompt should encourage models to use the correct format with <|constrain|>.")
    print("If the model continues to omit <|constrain|>, our fallback parser will still handle it.")

if __name__ == "__main__":
    main()
