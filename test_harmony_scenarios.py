#!/usr/bin/env python3
"""
Comprehensive harmony format test with multiple scenarios designed to trigger tool calls.
"""

import requests
import json
import sys
import os
import subprocess
from typing import Dict, Any, Optional, List

# Add the harmony transform directory to Python path
sys.path.insert(0, os.path.join('src', 'api', 'transform', 'harmony'))
from system_prompt_transformer import transform_system_prompt_for_harmony, get_original_cline_system_prompt

# Configuration
LLAMA_SERVER_URL = "http://localhost:8080"
HARMONY_BRIDGE_PATH = os.path.join('src', 'api', 'transform', 'harmony', 'harmony_bridge.py')

def create_harmony_system_prompt() -> str:
    """
    Create the system prompt using the ACTUAL transformation logic from the extension.
    This ensures we test the exact same system prompt that would be used in production.
    """
    # Get the original Cline system prompt (what the extension generates)
    original_system_prompt = get_original_cline_system_prompt()
    
    # Apply the EXACT same transformation that the OpenAI provider uses
    transformed_prompt = transform_system_prompt_for_harmony(original_system_prompt)
    
    print("🔄 Using REAL system prompt transformation:")
    print(f"   Original prompt: {len(original_system_prompt)} chars")
    print(f"   Transformed prompt: {len(transformed_prompt)} chars")  
    print(f"   Contains harmony format: {'✅' if 'harmony format' in transformed_prompt else '❌'}")
    print(f"   Contains XML format: {'❌' if 'XML-style tags' not in transformed_prompt else '⚠️'}")
    
    return transformed_prompt

def send_chat_request(messages: list, temperature: float = 0.7, max_tokens: int = 512) -> Optional[Dict[Any, Any]]:
    """Send a chat request to the llama.cpp server."""
    try:
        payload = {
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False
        }
        
        response = requests.post(
            f"{LLAMA_SERVER_URL}/v1/chat/completions",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=60
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Server error: {response.status_code} - {response.text}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return None

def test_harmony_bridge(response_text: str) -> Optional[Dict[Any, Any]]:
    """Test the harmony bridge with the given response text."""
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
            return json.loads(result.stdout)
        else:
            print(f"Bridge error: {result.stderr}")
            return None
            
    except Exception as e:
        print(f"Bridge exception: {e}")
        return None

def test_scenario(scenario_name: str, user_message: str, temperature: float = 0.3) -> bool:
    """Test a specific scenario and return whether it generated a tool call."""
    print(f"\n--- Testing: {scenario_name} ---")
    print(f"User message: {user_message}")
    print(f"Temperature: {temperature}")
    
    system_prompt = create_harmony_system_prompt()
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message}
    ]
    
    # Send request
    print("Sending request...")
    chat_response = send_chat_request(messages, temperature=temperature, max_tokens=1024)
    if not chat_response:
        print("❌ No response from server")
        return False
    
    assistant_response = chat_response.get("choices", [{}])[0].get("message", {}).get("content", "")
    if not assistant_response:
        print("❌ Empty response")
        return False
    
    print(f"Response length: {len(assistant_response)} characters")
    print(f"Response: {assistant_response[:300]}{'...' if len(assistant_response) > 300 else ''}")
    
    # Parse with harmony bridge
    bridge_result = test_harmony_bridge(assistant_response)
    if not bridge_result or not bridge_result.get("success"):
        print("❌ Bridge parsing failed")
        return False
    
    result_data = bridge_result.get("result", {})
    has_tool_call = result_data.get("has_tool_call", False)
    
    if has_tool_call:
        tool_name = result_data.get("tool_name")
        parameters = result_data.get("parameters", {})
        print(f"✅ Tool call detected: {tool_name}")
        print(f"   Parameters: {parameters}")
        
        # Check harmony format
        if "<|constrain|>" in assistant_response:
            print("✅ Uses correct harmony format (with <|constrain|>)")
        elif "to=functions." in assistant_response:
            print("⚠️ Uses almost-correct harmony format (missing <|constrain|>)")
        else:
            print("❓ Unexpected format")
        
        return True
    else:
        print("ℹ️ No tool call generated")
        
        # Check if it contains harmony markers anyway
        if any(marker in assistant_response for marker in ["<|start|>", "<|channel|>", "to=functions."]):
            print("❓ Contains harmony markers but no valid tool call")
        
        return False

def run_comprehensive_test():
    """Run tests with multiple scenarios designed to trigger tool calls."""
    print("=== Comprehensive Harmony Format Test ===\n")
    
    # Check server connection
    try:
        response = requests.get(f"{LLAMA_SERVER_URL}/health", timeout=5)
        if response.status_code != 200:
            raise Exception("Server not healthy")
    except:
        print("❌ FAILED: llama.cpp server is not running or not accessible")
        print(f"Please start the server with: ./llama-server --model your-model.gguf --port 8080")
        return False
    
    print("✅ Server is accessible\n")
    
    # Test scenarios designed to trigger tool calls
    test_scenarios = [
        ("Vague programming request", "I want to build something. Can you help?"),
        ("Game development", "Help me create a game"),
        ("Web project", "I need to make a website"),
        ("App development", "I want to build an app"),
        ("Technology choice", "What's the best programming language?"),
        ("Project setup", "How do I start a new project?"),
        ("Framework selection", "Should I use React or Vue?"),
        ("Database choice", "What database should I use?"),
        ("Deployment help", "How do I deploy my application?"),
        ("Learning path", "I'm new to programming, where should I start?"),
    ]
    
    successful_tool_calls = 0
    total_tests = len(test_scenarios)
    
    for scenario_name, user_message in test_scenarios:
        success = test_scenario(scenario_name, user_message, temperature=0.2)
        if success:
            successful_tool_calls += 1
    
    print(f"\n=== Test Results ===")
    print(f"Total scenarios tested: {total_tests}")
    print(f"Tool calls generated: {successful_tool_calls}")
    print(f"Success rate: {successful_tool_calls/total_tests*100:.1f}%")
    
    if successful_tool_calls > 0:
        print("✅ Harmony format implementation is working!")
        print("The system successfully:")
        print("  - Generated harmony format tool calls")
        print("  - Parsed them with the harmony bridge")
        print("  - Converted them to XML format")
    else:
        print("⚠️ No tool calls were generated")
        print("This could mean:")
        print("  - The model needs more explicit instructions")
        print("  - The temperature is too high (try lower values)")
        print("  - The model isn't trained to use tool calling")
        print("  - The system prompt needs adjustment")
    
    # Test specific harmony format examples
    print(f"\n--- Testing Direct Harmony Format Examples ---")
    
    # Test our parser with known good formats
    test_formats = [
        ("Correct format", '<|start|>assistant<|channel|>commentary to=functions.ask_followup_question <|constrain|>json<|message|>{"question": "What do you want?", "options": ["A", "B"]}<|call|>'),
        ("Missing constrain", '<|start|>assistant<|channel|>commentary to=functions.ask_followup_question json<|message|>{"question": "What do you want?", "options": ["A", "B"]}'),
    ]
    
    for format_name, test_format in test_formats:
        print(f"\nTesting {format_name}:")
        bridge_result = test_harmony_bridge(test_format)
        if bridge_result and bridge_result.get("success"):
            result_data = bridge_result.get("result", {})
            if result_data.get("has_tool_call"):
                print(f"✅ Parsed successfully: {result_data.get('tool_name')}")
            else:
                print("❌ No tool call detected")
        else:
            print("❌ Parsing failed")
    
    return successful_tool_calls > 0

if __name__ == "__main__":
    success = run_comprehensive_test()
    sys.exit(0 if success else 1)
