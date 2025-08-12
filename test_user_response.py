#!/usr/bin/env python3
"""
Test the exact response pattern from the user's logs
"""

import sys
import json
import os

# Add the harmony bridge directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src', 'api', 'transform', 'harmony'))

from harmony_bridge import HarmonyBridge

def test_exact_user_response():
    """Test the exact response pattern from user's logs"""
    bridge = HarmonyBridge()
    
    # This is the exact response from the user's logs
    user_response = '''<|channel|>analysis<|message|>We have user wants simple tanks game, platform JavaScript/HTML/CSS. Need to decide architecture: use Canvas API or maybe use a library like p5.js or Phaser. For simplicity, use plain Canvas. Need to create project structure: index.html, style.css, main.js. Provide plan: create folder structure, set up canvas, implement tank objects, movement, shooting, collision, simple AI. Ask if they want multiplayer? Probably single player vs AI. Ask if they want any specific features: tank movement, shooting, walls, obstacles. Also ask about resolution, number of tanks, etc. Also ask if they want to use any build tools? Probably just static files. Ask if they want to run via local server? Provide instructions. Also ask if they want to use any physics library? Probably not.

Let's ask clarifying questions.<|start|>assistant<|channel|>commentary to=ask_followup_question json<|message|>{"question":"Do you want any specific features for the tanks game? For example: tank movement controls, shooting, walls/obstacles, AI opponents, scoring, or multiplayer? Also, what resolution or canvas size would you like?","options":["Basic single tank with shooting", "Two tanks with AI", "Multiplayer over network", "Other (please specify)"]}'''

    print("Testing exact user response pattern...")
    print("=" * 70)
    
    result = bridge.parse_harmony_response(user_response)
    
    if result["success"]:
        result_data = result["result"]
        print(f"Parse result: {result_data['type']}")
        
        if result_data["type"] == "tool_call":
            print(f"Tool name: {result_data['tool_name']}")
            print(f"Parameters:")
            for key, value in result_data['parameters'].items():
                if key == 'question':
                    print(f"  {key}: {value}")
                elif key == 'options':
                    print(f"  {key}: {json.dumps(value, indent=4)}")
                else:
                    print(f"  {key}: {value}")
            
            # Test XML generation
            xml_result = bridge.extract_tool_calls(user_response)
            if xml_result["success"]:
                xml_data = xml_result["result"]
                if xml_data["has_tool_call"]:
                    print(f"\nXML Tool: {xml_data['tool_name']}")
                    print(f"XML Format:\n{xml_data['xml_format']}")
                    
                    # Check if options are properly formatted
                    if 'options' in xml_data['xml_format']:
                        if '["Basic single tank' in xml_data['xml_format']:
                            print("✅ Options are properly formatted as JSON array")
                        else:
                            print("❌ Options are NOT properly formatted")
                else:
                    print("❌ No tool call found in XML extraction")
            else:
                print(f"❌ XML extraction error: {xml_result['error']}")
        else:
            print(f"Content: {result_data.get('content', 'N/A')[:100]}...")
    else:
        print(f"❌ Parse error: {result['error']}")

if __name__ == "__main__":
    test_exact_user_response()
