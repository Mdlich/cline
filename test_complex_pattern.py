#!/usr/bin/env python3
"""
Test the updated regex pattern for complex harmony format
"""

import sys
import json
import os
import re

# Add the harmony bridge directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src', 'api', 'transform', 'harmony'))

from harmony_bridge import HarmonyBridge

def test_complex_pattern():
    """Test the complex harmony format pattern"""
    bridge = HarmonyBridge()
    
    # This is the actual response from the logs
    complex_response = '''<|channel|>analysis<|message|>We have user wants simple tanks game, platform JavaScript/HTML/CSS. Need to decide architecture: use Canvas API, maybe use a simple game loop, physics, collision detection. Ask about desired features: number of tanks, controls, multiplayer? Probably single player with keyboard. Ask about assets: tank sprites? Use simple shapes. Ask about difficulty: 2D top-down. Ask about build environment: Node? Use npm? Should we create a simple index.html with script. Ask about whether they want to use any library like p5.js or just vanilla. Ask about whether they want to run locally. Also ask about whether they want to use TypeScript? They said JavaScript/HTML/CSS. So plain JS.

Also ask about whether they want to use any physics engine? Probably not.

Also ask about whether they want to use any build tools like webpack? Probably not.

Also ask about whether they want to use any asset files? We can generate simple shapes.

Also ask about whether they want to use any specific controls: arrow keys to move, space to shoot.

Also ask about whether they want to support multiple tanks? Maybe just one.

Also ask about whether they want to support collision with walls.

Also ask about whether they want to support scoring.

Also ask about whether they want to support a simple UI.

Also ask about whether they want to use any external libraries.

Also ask about whether they want to use any packaging.

Also ask about whether they want to use any test.

Also ask about whether they want to use any version control.

Also ask about whether they want to use any environment.

Also ask about whether they want to use any packaging.

Also ask about whether they want to use any build.

Also ask about whether they want to use any.

Ok, we need to ask clarifying questions: what features? single or multiplayer? controls? assets? any library? Should we use p5.js? Or just vanilla Canvas.

Also ask about whether they want to use any build system.

Also ask about whether they want to use any packaging.

Also ask about whether they want to use any.

Ok, let's ask a set of questions.<|start|>assistant<|channel|>plan_mode_respond<|channel|>commentary to=commentary json<|message|>{"response":"I need more details about the desired features and constraints for the simple tanks game. Specifically:\\n1. Should the game be single‑player or support multiple tanks (e.g., two‑player local or networked)?\\n2. What controls do you want (arrow keys, WASD, mouse, etc.)?\\n3. Do you have any tank or projectile assets, or should we use simple shapes?\\n4. Do you want a top‑down view or side‑view?\\n5. Should we use any external libraries (e.g., p5.js, Phaser, or just vanilla Canvas)?\\n6. Do you need a build system (npm, webpack) or just a single HTML file that runs in the browser?\\n7. Any scoring, health, or UI elements?\\n8. Any specific performance or compatibility constraints (mobile, desktop, older browsers)?\\nOnce I have these answers, I can outline the architecture, file structure, and implementation steps."}<|end|>'''

    print("Testing complex harmony format parsing...")
    print("=" * 60)
    
    result = bridge.parse_harmony_response(complex_response)
    
    if result["success"]:
        result_data = result["result"]
        print(f"Parse result: {result_data['type']}")
        
        if result_data["type"] == "tool_call":
            print(f"Tool name: {result_data['tool_name']}")
            print(f"Parameters: {json.dumps(result_data['parameters'], indent=2)}")
            
            # Now test XML generation
            xml_result = bridge.extract_tool_calls(complex_response)
            if xml_result["success"]:
                xml_data = xml_result["result"]
                if xml_data["has_tool_call"]:
                    print(f"\nXML Tool: {xml_data['tool_name']}")
                    print(f"XML Format:\n{xml_data['xml_format']}")
                else:
                    print("\nNo tool call found in XML extraction")
            else:
                print(f"\nXML extraction error: {xml_result['error']}")
        else:
            print(f"Content: {result_data.get('content', 'N/A')[:100]}...")
    else:
        print(f"Error: {result['error']}")

if __name__ == "__main__":
    test_complex_pattern()
