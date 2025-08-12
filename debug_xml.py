#!/usr/bin/env python3
"""
Debug script to test the exact case from the logs
"""

import sys
import json
import os

# Add the harmony bridge directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src', 'api', 'transform', 'harmony'))

from harmony_bridge import HarmonyBridge

def debug_exact_case():
    """Debug the exact case from the logs"""
    bridge = HarmonyBridge()
    
    # This should match exactly what's happening in production
    # Simulating the scenario where we have the right parameters but wrong XML
    parameters = {
        "question": "Which platform/language would you like to use for the simple tanks game?",
        "options": [
            "Web (JavaScript/TypeScript with Canvas or WebGL)",
            "Python with Pygame",
            "C# with Unity", 
            "Java with LibGDX",
            "Other (please specify)"
        ]
    }
    
    print("Testing XML generation with exact parameters from logs...")
    print("=" * 60)
    
    # Manually test the XML generation part
    tool_name = "ask_followup_question"
    xml_parts = [f"<{tool_name}>"]
    
    for key, value in parameters.items():
        print(f"\nProcessing parameter: {key}")
        print(f"Value type: {type(value)}")
        print(f"Value: {value}")
        
        # Handle different parameter types appropriately for XML
        if isinstance(value, (dict, list)):
            # Convert complex objects and arrays to JSON format that Cline expects
            formatted_value = json.dumps(value)
            xml_parts.append(f"<{key}>{formatted_value}</{key}>")
            print(f"Formatted as JSON: {formatted_value}")
        elif isinstance(value, bool):
            # Convert boolean to lowercase string as expected by XML
            formatted_value = str(value).lower()
            xml_parts.append(f"<{key}>{formatted_value}</{key}>")
            print(f"Formatted as boolean: {formatted_value}")
        elif value is None:
            # Handle null values
            xml_parts.append(f"<{key}></{key}>")
            print("Formatted as null")
        else:
            # Handle strings, numbers, and other primitives
            xml_parts.append(f"<{key}>{value}</{key}>")
            print(f"Formatted as primitive: {value}")
    
    xml_parts.append(f"</{tool_name}>")
    xml_tool_call = "\n".join(xml_parts)
    
    print(f"\nFinal XML:")
    print(xml_tool_call)
    
    # Also test via the full extract_tool_calls method
    print("\n" + "=" * 60)
    print("Testing via extract_tool_calls method...")
    
    # Create a proper harmony format response
    harmony_response = f'<|start|>assistant<|channel|>commentary to=ask_followup_question json<|message|>{json.dumps(parameters)}<|end|>'
    print(f"Harmony response: {harmony_response}")
    
    result = bridge.extract_tool_calls(harmony_response)
    if result["success"]:
        print(f"Extract result: {json.dumps(result['result'], indent=2)}")
    else:
        print(f"Error: {result['error']}")

if __name__ == "__main__":
    debug_exact_case()
