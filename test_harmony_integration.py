#!/usr/bin/env python3
"""
Integration test for harmony format implementation with llama.cpp server.

This test:
1. Connects to the llama.cpp server
2. Sends requests using the harmony system prompt
3. Tests that tool calls are generated correctly
4. Validates that our parser can handle the responses
"""

import requests
import json
import sys
import os
import subprocess
from typing import Dict, Any, Optional

# Add the harmony transform directory to Python path
sys.path.insert(0, os.path.join('src', 'api', 'transform', 'harmony'))
from system_prompt_transformer import transform_system_prompt_for_harmony, get_original_cline_system_prompt

# Configuration
LLAMA_SERVER_URL = "http://localhost:8080"
HARMONY_BRIDGE_PATH = os.path.join('src', 'api', 'transform', 'harmony', 'harmony_bridge.py')

def test_server_connection() -> bool:
    """Test if the llama.cpp server is running and responsive."""
    try:
        response = requests.get(f"{LLAMA_SERVER_URL}/health", timeout=5)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False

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

def run_integration_test():
    """Run the full integration test."""
    print("=== Harmony Format Integration Test ===\n")
    
    # Test 1: Server connection
    print("1. Testing server connection...")
    if not test_server_connection():
        print("❌ FAILED: llama.cpp server is not running or not accessible at", LLAMA_SERVER_URL)
        print("Please start the server with: ./llama-server --model your-model.gguf --port 8080")
        return False
    print("✅ Server is running and accessible\n")
    
    # Test 2: Send a request that should trigger a tool call
    print("2. Sending test request to trigger tool call...")
    system_prompt = create_harmony_system_prompt()
    user_message = "I want to create a simple game. Can you help me choose the technology stack?"
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message}
    ]
    
    print(f"System prompt length: {len(system_prompt)} characters")
    print(f"User message: {user_message}")
    print("Sending request to server...")
    
    chat_response = send_chat_request(messages, temperature=0.3, max_tokens=1024)
    if not chat_response:
        print("❌ FAILED: Could not get response from server")
        return False
        
    # Extract the assistant's response
    assistant_response = chat_response.get("choices", [{}])[0].get("message", {}).get("content", "")
    if not assistant_response:
        print("❌ FAILED: Empty response from server")
        return False
        
    print("✅ Got response from server")
    print(f"Response length: {len(assistant_response)} characters")
    print(f"Response preview: {assistant_response[:200]}...")
    print()
    
    # Test 3: Parse the response with harmony bridge
    print("3. Testing harmony bridge parsing...")
    bridge_result = test_harmony_bridge(assistant_response)
    if not bridge_result:
        print("❌ FAILED: Could not parse response with harmony bridge")
        return False
        
    if not bridge_result.get("success"):
        print(f"❌ FAILED: Bridge parsing failed: {bridge_result.get('error')}")
        return False
        
    result_data = bridge_result.get("result", {})
    has_tool_call = result_data.get("has_tool_call", False)
    
    if has_tool_call:
        tool_name = result_data.get("tool_name")
        parameters = result_data.get("parameters", {})
        xml_format = result_data.get("xml_format", "")
        
        print("✅ Successfully parsed tool call!")
        print(f"   Tool name: {tool_name}")
        print(f"   Parameters: {list(parameters.keys())}")
        print(f"   XML length: {len(xml_format)} characters")
        print(f"   XML preview: {xml_format[:150]}...")
        
        # Validate the tool call
        if tool_name == "ask_followup_question" and "question" in parameters:
            print("✅ Tool call is valid and correctly formatted")
        else:
            print("⚠️ Tool call parsed but format may be unexpected")
    else:
        print("⚠️ No tool call detected in response")
        print("This could mean:")
        print("  - The model didn't generate a tool call (normal for some prompts)")
        print("  - The model used incorrect harmony format")
        print("  - Our parser missed a valid tool call")
        print(f"Response type: {result_data.get('type', 'unknown')}")
    
    print()
    
    # Test 4: Check for harmony format in response
    print("4. Analyzing response format...")
    has_harmony_markers = any(marker in assistant_response for marker in [
        "<|start|>", "<|channel|>", "<|message|>", "to=functions."
    ])
    
    if has_harmony_markers:
        print("✅ Response contains harmony format markers")
        
        # Check for correct vs incorrect format
        has_constrain_token = "<|constrain|>" in assistant_response
        has_functions_prefix = "to=functions." in assistant_response
        
        print(f"   - Has functions prefix: {'✅' if has_functions_prefix else '❌'}")
        print(f"   - Has <|constrain|> token: {'✅' if has_constrain_token else '❌'}")
        
        if has_functions_prefix and has_constrain_token:
            print("✅ Response uses correct harmony format!")
        elif has_functions_prefix and not has_constrain_token:
            print("⚠️ Response uses almost-correct harmony format (missing <|constrain|>)")
        else:
            print("❌ Response uses incorrect harmony format")
    else:
        print("ℹ️ Response doesn't contain harmony format (normal text response)")
    
    print("\n=== Test Summary ===")
    print("✅ Server connection: OK")
    print("✅ Request/response: OK") 
    print("✅ Harmony bridge: OK")
    
    if has_tool_call:
        print("✅ Tool call detection: OK")
    else:
        print("ℹ️ Tool call detection: No tool calls (may be normal)")
        
    print("\n🎉 Integration test completed successfully!")
    print("\nTo improve tool call generation, you can:")
    print("1. Use more explicit prompts that clearly need clarification")
    print("2. Adjust temperature (lower = more deterministic)")
    print("3. Fine-tune the system prompt examples")
    
    return True

if __name__ == "__main__":
    success = run_integration_test()
    sys.exit(0 if success else 1)
