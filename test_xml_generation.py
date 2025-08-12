#!/usr/bin/env python3
"""
Test script to verify XML generation for different tool parameter types
"""

import sys
import json
import os

# Add the harmony bridge directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src', 'api', 'transform', 'harmony'))

from harmony_bridge import HarmonyBridge

def test_xml_generation():
    """Test XML generation for different parameter types"""
    bridge = HarmonyBridge()
    
    test_cases = [
        {
            "name": "ask_followup_question with array",
            "harmony_response": '<|start|>assistant<|channel|>commentary to=ask_followup_question json<|message|>{"question": "Which approach would you prefer?", "options": ["Option A", "Option B", "Option C"]}<|end|>',
            "expected_tool": "ask_followup_question",
            "expected_params": {
                "question": "Which approach would you prefer?",
                "options": ["Option A", "Option B", "Option C"]
            }
        },
        {
            "name": "bash tool with boolean",
            "harmony_response": '<|start|>assistant<|channel|>commentary to=bash json<|message|>{"command": "npm install", "requires_approval": true}<|end|>',
            "expected_tool": "bash",
            "expected_params": {
                "command": "npm install", 
                "requires_approval": True
            }
        },
        {
            "name": "edit tool with complex array",
            "harmony_response": '<|start|>assistant<|channel|>commentary to=MultiEdit json<|message|>{"file_path": "/path/to/file.ts", "edits": [{"old_string": "old code", "new_string": "new code"}]}<|end|>',
            "expected_tool": "MultiEdit",
            "expected_params": {
                "file_path": "/path/to/file.ts",
                "edits": [{"old_string": "old code", "new_string": "new code"}]
            }
        },
        {
            "name": "mcp tool with object",
            "harmony_response": '<|start|>assistant<|channel|>commentary to=UseMCPTool json<|message|>{"server_name": "test_server", "tool_name": "test_tool", "arguments": {"param1": "value1", "param2": 42}}<|end|>',
            "expected_tool": "UseMCPTool",
            "expected_params": {
                "server_name": "test_server",
                "tool_name": "test_tool", 
                "arguments": {"param1": "value1", "param2": 42}
            }
        }
    ]
    
    print("Testing XML generation for different parameter types...")
    print("=" * 60)
    
    for test_case in test_cases:
        print(f"\nTest: {test_case['name']}")
        print("-" * 40)
        
        # Extract tool call
        result = bridge.extract_tool_calls(test_case["harmony_response"])
        
        if result["success"]:
            result_data = result["result"]
            if result_data["has_tool_call"]:
                print(f"✓ Tool detected: {result_data['tool_name']}")
                print(f"✓ Parameters parsed: {result_data['parameters']}")
                print(f"✓ XML format:\n{result_data['xml_format']}")
                
                # Verify tool name
                if result_data["tool_name"] == test_case["expected_tool"]:
                    print("✓ Tool name matches expected")
                else:
                    print(f"✗ Tool name mismatch: got {result_data['tool_name']}, expected {test_case['expected_tool']}")
                
                # Verify parameters
                if result_data["parameters"] == test_case["expected_params"]:
                    print("✓ Parameters match expected")
                else:
                    print(f"✗ Parameter mismatch:")
                    print(f"  Got: {result_data['parameters']}")
                    print(f"  Expected: {test_case['expected_params']}")
            else:
                print("✗ No tool call detected")
        else:
            print(f"✗ Error: {result['error']}")
            
    print("\n" + "=" * 60)
    print("Test completed!")

if __name__ == "__main__":
    test_xml_generation()
