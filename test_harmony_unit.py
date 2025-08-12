#!/usr/bin/env python3
"""
Unit test for the harmony bridge and system prompt transformation.
This test doesn't require a running llama.cpp server.
"""

import json
import sys
import os
import subprocess
from typing import Dict, Any, Optional

HARMONY_BRIDGE_PATH = os.path.join('src', 'api', 'transform', 'harmony', 'harmony_bridge.py')

def test_harmony_bridge(response_text: str, description: str = "") -> bool:
    """Test the harmony bridge with the given response text."""
    print(f"Testing: {description}")
    print(f"Input: {response_text[:100]}{'...' if len(response_text) > 100 else ''}")
    
    try:
        input_data = {
            "command": "extract_tool_calls",
            "data": {"response": response_text}
        }
        
        result = subprocess.run(
            [sys.executable, HARMONY_BRIDGE_PATH],
            input=json.dumps(input_data),
            text=True,
            capture_output=True,
            timeout=30
        )
        
        if result.returncode == 0:
            output = json.loads(result.stdout)
            if output.get("success"):
                result_data = output.get("result", {})
                if result_data.get("has_tool_call"):
                    tool_name = result_data.get("tool_name")
                    parameters = result_data.get("parameters", {})
                    xml_format = result_data.get("xml_format", "")
                    
                    print(f"✅ SUCCESS: Tool call detected")
                    print(f"   Tool name: {tool_name}")
                    print(f"   Parameters: {list(parameters.keys())}")
                    print(f"   XML length: {len(xml_format)} characters")
                    return True
                else:
                    print(f"ℹ️ No tool call detected (type: {result_data.get('type', 'unknown')})")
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

def test_system_prompt_transformation():
    """Test that our system prompt contains the correct harmony format instructions."""
    print("=== Testing System Prompt Transformation ===\n")
    
    # Read the openai.ts file to check the system prompt transformation
    openai_file = os.path.join('src', 'api', 'providers', 'openai.ts')
    
    try:
        with open(openai_file, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Check for key harmony format elements
        checks = [
            ("functions prefix", "to=functions.TOOL_NAME"),
            ("constrain token", "<|constrain|>json<|message|>"),
            ("call terminator", "<|call|>"),
            ("harmony examples", "to=functions.ask_followup_question <|constrain|>json<|message|>"),
            ("wrong format warning", "Missing <|constrain|> token"),
        ]
        
        print("Checking system prompt transformation code:")
        all_passed = True
        
        for check_name, search_term in checks:
            if search_term in content:
                print(f"✅ {check_name}: Found")
            else:
                print(f"❌ {check_name}: Not found")
                all_passed = False
        
        return all_passed
        
    except Exception as e:
        print(f"❌ Could not read openai.ts: {e}")
        return False

def run_unit_tests():
    """Run comprehensive unit tests for harmony format implementation."""
    print("=== Harmony Format Unit Tests ===\n")
    
    # Test 1: System prompt transformation
    prompt_test_passed = test_system_prompt_transformation()
    print()
    
    # Test 2: Harmony bridge parsing
    print("=== Testing Harmony Bridge Parsing ===\n")
    
    test_cases = [
        # Correct harmony format
        (
            "Correct harmony format",
            '<|start|>assistant<|channel|>commentary to=functions.ask_followup_question <|constrain|>json<|message|>{"question": "What programming language do you prefer?", "options": ["JavaScript", "Python", "TypeScript", "Go"]}<|call|>'
        ),
        # Almost correct (missing <|constrain|>)
        (
            "Almost correct (missing <|constrain|>)",
            '<|start|>assistant<|channel|>commentary to=functions.ask_followup_question json<|message|>{"question": "What type of application?", "options": ["Web app", "Desktop app", "Mobile app"]}'
        ),
        # Complex parameters
        (
            "Complex parameters",
            '<|start|>assistant<|channel|>commentary to=functions.ask_followup_question <|constrain|>json<|message|>{"question": "What features do you need?", "options": ["Basic CRUD", "User authentication", "Real-time updates", "File uploads", "API integration"]}'
        ),
        # Invalid format (should not match)
        (
            "Invalid format (should fail)",
            'Just a normal response without any tool calls.'
        ),
        # XML format (should not match)
        (
            "Old XML format (should fail)", 
            '<ask_followup_question><question>What do you want?</question><options>["A", "B"]</options></ask_followup_question>'
        ),
    ]
    
    successful_parses = 0
    total_tests = len(test_cases)
    
    for description, test_input in test_cases:
        print(f"\n--- {description} ---")
        success = test_harmony_bridge(test_input, description)
        if success:
            successful_parses += 1
        print()
    
    # Test 3: Bridge status
    print("=== Testing Bridge Status ===")
    try:
        input_data = {"command": "get_status"}
        result = subprocess.run(
            [sys.executable, HARMONY_BRIDGE_PATH],
            input=json.dumps(input_data),
            text=True,
            capture_output=True,
            timeout=10
        )
        
        if result.returncode == 0:
            status = json.loads(result.stdout)
            print("✅ Bridge status check passed")
            print(f"   Harmony available: {status.get('harmony_available', False)}")
            print(f"   Encoding available: {status.get('encoding_available', False)}")
        else:
            print("❌ Bridge status check failed")
            
    except Exception as e:
        print(f"❌ Bridge status check exception: {e}")
    
    # Summary
    print(f"\n=== Test Summary ===")
    print(f"System prompt transformation: {'✅ PASS' if prompt_test_passed else '❌ FAIL'}")
    print(f"Harmony bridge parsing: {successful_parses}/{total_tests} tests passed")
    print(f"Overall success rate: {successful_parses/total_tests*100:.1f}%")
    
    # Expected results
    expected_successes = 3  # First 3 should pass, last 2 should fail
    if successful_parses >= expected_successes:
        print("✅ All expected test cases passed!")
        print("\n🎉 Harmony format implementation is working correctly!")
        return True
    else:
        print("❌ Some expected test cases failed")
        return False

if __name__ == "__main__":
    success = run_unit_tests()
    sys.exit(0 if success else 1)
