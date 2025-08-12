#!/usr/bin/env python3
"""
Test script for the Harmony Bridge

This script tests the Python bridge to ensure it's working correctly
with the OpenAI Harmony library.
"""

import json
import subprocess
import sys
import tempfile
import os

def test_bridge():
    """Test the harmony bridge functionality"""
    print("🧪 Testing Harmony Bridge...")
    
    # Path to bridge script
    bridge_script = os.path.join(os.path.dirname(__file__), "src", "api", "transform", "harmony", "harmony_bridge.py")
    python_exe = os.path.join(".venv", "Scripts", "python.exe")
    
    print(f"Using Python: {python_exe}")
    print(f"Bridge script: {bridge_script}")
    
    # Test 1: Get Status
    print("\n📊 Test 1: Get Status")
    request = {
        "command": "get_status"
    }
    
    result = run_bridge_command(python_exe, bridge_script, request)
    if result:
        print("✅ Status command successful")
        print(f"   Harmony available: {result.get('result', {}).get('harmony_available')}")
        print(f"   Encoding ready: {result.get('result', {}).get('encoding_ready')}")
    else:
        print("❌ Status command failed")
        return False
    
    # Test 2: Transform to Harmony
    print("\n🔄 Test 2: Transform to Harmony")
    messages = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Hello, can you help me write a Python function?"}
    ]
    
    request = {
        "command": "transform_to_harmony",
        "data": messages
    }
    
    result = run_bridge_command(python_exe, bridge_script, request)
    if result and result.get('success'):
        print("✅ Transform to harmony successful")
        token_count = result.get('result', {}).get('token_count', 0)
        print(f"   Generated {token_count} tokens")
        tokens = result.get('result', {}).get('tokens', [])
        print(f"   First 10 tokens: {tokens[:10] if tokens else 'None'}")
    else:
        print("❌ Transform to harmony failed")
        print(f"   Error: {result.get('error') if result else 'No result'}")
        return False
    
    # Test 3: Get Token Count
    print("\n🔢 Test 3: Get Token Count")
    request = {
        "command": "get_token_count",
        "data": messages
    }
    
    result = run_bridge_command(python_exe, bridge_script, request)
    if result and result.get('success'):
        print("✅ Token count successful")
        count = result.get('result', {}).get('token_count', 0)
        print(f"   Token count: {count}")
    else:
        print("❌ Token count failed")
        print(f"   Error: {result.get('error') if result else 'No result'}")
    
    # Test 4: Validate Harmony
    print("\n✅ Test 4: Validate Harmony")
    request = {
        "command": "validate_harmony",
        "data": messages
    }
    
    result = run_bridge_command(python_exe, bridge_script, request)
    if result and result.get('success'):
        print("✅ Validation successful")
        is_valid = result.get('result', {}).get('valid', False)
        print(f"   Valid: {is_valid}")
        msg_count = result.get('result', {}).get('message_count', 0)
        print(f"   Message count: {msg_count}")
    else:
        print("❌ Validation failed")
        print(f"   Error: {result.get('error') if result else 'No result'}")
    
    # Test 5: Error Handling
    print("\n🚫 Test 5: Error Handling")
    request = {
        "command": "unknown_command",
        "data": []
    }
    
    result = run_bridge_command(python_exe, bridge_script, request)
    if result and not result.get('success'):
        print("✅ Error handling working")
        print(f"   Expected error: {result.get('error')}")
    else:
        print("❌ Error handling not working properly")
    
    print("\n🎉 All bridge tests completed!")
    return True

def run_bridge_command(python_exe, bridge_script, request):
    """Run a command through the bridge and return the result"""
    try:
        # Convert request to JSON
        request_json = json.dumps(request)
        
        # Run the bridge script
        process = subprocess.Popen(
            [python_exe, bridge_script],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Send request and get response
        try:
            stdout, stderr = process.communicate(input=request_json, timeout=30)
        except subprocess.TimeoutExpired:
            process.kill()
            print("Bridge command timed out")
            return None
        
        if process.returncode == 0:
            try:
                return json.loads(stdout)
            except json.JSONDecodeError as e:
                print(f"Failed to parse response: {e}")
                print(f"Stdout: {stdout}")
                print(f"Stderr: {stderr}")
                return None
        else:
            print(f"Bridge process failed with code {process.returncode}")
            print(f"Stdout: {stdout}")
            print(f"Stderr: {stderr}")
            return None
            
    except Exception as e:
        print(f"Error running bridge command: {e}")
        return None

if __name__ == "__main__":
    success = test_bridge()
    sys.exit(0 if success else 1)
