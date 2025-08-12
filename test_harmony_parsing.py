#!/usr/bin/env python3

# Test script to verify the harmony parsing works with the current model output

import re
import json

def test_harmony_parsing():
    # This is the actual response from the screenshot
    response_text = '''<|channel|>analysis<|message|>We need to plan building a simple tanks game. The environment has no files. We need to gather info: what language? The user didn't specify. We need to ask clarifying questions: target platform (web, desktop), language preference, any libraries? Also ask about scope: simple tanks game: maybe 2D, simple controls, maybe using canvas or pygame. Also ask about assets? We need to propose plan: create project structure, choose framework, implement game loop, rendering, input, physics, collision, etc. Ask for preferences. Also ask if they want to run locally, or just code skeleton. Also ask if they want to use TypeScript/JavaScript, Python, C#, etc. Also ask about any constraints: Windows only? They are on Windows. So we can use Node.js or Python. Let's ask for language preference and platform. Also ask about any existing code or libraries. Also ask about desired features: number of tanks, AI, multiplayer? Keep simple.

We need to ask follow-up question. Use ask_followup_question tool.<|start|>assistant<|channel|>commentary to=functions.ask_followup_question json<|message|>{"question":"What programming language and platform would you like to use for the simple tanks game? For example, a web-based game using JavaScript/HTML5 Canvas, a desktop game using Python with Pygame, or a C# Unity project. Also let me know if you have any specific requirements or constraints (e.g., asset usage, multiplayer, AI, etc.).","options":["Web-based (JavaScript/HTML5 Canvas)","Desktop (Python/Pygame)","Desktop (C#/Unity)","Other"]}'''

    print("Testing harmony format parsing...")
    print("=" * 50)
    
    # Test the proper harmony format pattern (should not match)
    proper_harmony = re.search(r'<\|start\|>assistant<\|channel\|>commentary to=functions\.(\w+)\s*<\|constrain\|>json<\|message\|>(.*?)(?:<\|call\|>|$)', response_text, re.DOTALL)
    if proper_harmony:
        print("✓ Found proper harmony format")
        print(f"  Tool name: {proper_harmony.group(1)}")
        print(f"  Content: {proper_harmony.group(2)[:100]}...")
    else:
        print("✗ Proper harmony format not found")
    
    # Test the almost-correct harmony format pattern (should match)
    almost_harmony = re.search(r'<\|start\|>assistant<\|channel\|>commentary to=functions\.(\w+)\s+json<\|message\|>(.*?)(?:<\|call\|>|$)', response_text, re.DOTALL)
    if almost_harmony:
        print("✓ Found almost-correct harmony format (missing <|constrain|>)")
        tool_name = almost_harmony.group(1)
        tool_content = almost_harmony.group(2).strip()
        print(f"  Tool name: {tool_name}")
        print(f"  Content: {tool_content[:100]}...")
        
        # Try to parse JSON
        try:
            tool_params = json.loads(tool_content)
            print("✓ JSON parsing successful")
            print(f"  Question: {tool_params.get('question', 'N/A')[:80]}...")
            print(f"  Options: {tool_params.get('options', [])}")
            
            # Generate XML (simplified)
            xml_format = f"<ask_followup_question>\n<question>{tool_params.get('question', '')}</question>\n"
            for i, option in enumerate(tool_params.get('options', [])):
                xml_format += f"<option{i+1}>{option}</option{i+1}>\n"
            xml_format += "</ask_followup_question>"
            
            print("✓ XML generation successful")
            print(f"  XML: {xml_format[:200]}...")
            
        except json.JSONDecodeError as e:
            print(f"✗ JSON parsing failed: {e}")
    else:
        print("✗ Almost-correct harmony format not found")

if __name__ == "__main__":
    test_harmony_parsing()
