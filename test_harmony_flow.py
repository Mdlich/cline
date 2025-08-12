#!/usr/bin/env python3
"""Test script to verify the complete harmony integration flow"""
import sys
import os
import subprocess
import json

# Test the harmony bridge directly
def test_harmony_bridge():
    print("🧪 Testing Harmony Bridge Integration...")
    
    # Test sample harmony response with tool call
    harmony_response = """<|start|>assistant<|channel|>commentary to=ask_followup_question json<|message|>{"question":"What type of game would you like to create?","options":["Puzzle Game","Action Game","Strategy Game"]}"""
    
    # Create a temporary test input file
    with open("test_input.json", "w") as f:
        json.dump({
            "action": "extract_tool_calls",
            "text": harmony_response
        }, f)
    
    try:
        # Test the Python bridge
        bridge_path = os.path.join("src", "api", "transform", "harmony", "harmony_bridge.py")
        result = subprocess.run([
            sys.executable, bridge_path
        ], input=json.dumps({
            "action": "extract_tool_calls", 
            "text": harmony_response
        }), capture_output=True, text=True)
        
        if result.returncode == 0:
            response = json.loads(result.stdout)
            print("✅ Bridge Response:", response)
            
            if response.get("has_tool_call") and response.get("xml_format"):
                print("🎉 SUCCESS: Harmony format successfully converted to XML tool call!")
                print("📋 Tool Name:", response.get("tool_name"))
                print("🔧 XML Format:")
                print(response.get("xml_format"))
                return True
            else:
                print("❌ FAILED: No tool call detected or conversion failed")
                return False
        else:
            print("❌ Bridge execution failed:", result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False
    finally:
        # Clean up
        if os.path.exists("test_input.json"):
            os.remove("test_input.json")

def test_harmony_transform():
    print("\n🔄 Testing Harmony Transform...")
    
    test_messages = [{"role": "user", "content": "Create a simple Tetris game"}]
    
    with open("test_transform.json", "w") as f:
        json.dump({
            "action": "transform_messages",
            "messages": test_messages
        }, f)
    
    try:
        bridge_path = os.path.join("src", "api", "transform", "harmony", "harmony_bridge.py")
        result = subprocess.run([
            sys.executable, bridge_path
        ], input=json.dumps({
            "action": "transform_messages",
            "messages": test_messages
        }), capture_output=True, text=True)
        
        if result.returncode == 0:
            response = json.loads(result.stdout)
            print("✅ Transform Response:", response)
            return True
        else:
            print("❌ Transform failed:", result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ Transform test failed: {e}")
        return False
    finally:
        if os.path.exists("test_transform.json"):
            os.remove("test_transform.json")

if __name__ == "__main__":
    print("🚀 Harmony Integration Flow Test")
    print("=" * 50)
    
    success = True
    success &= test_harmony_bridge()
    success &= test_harmony_transform()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 ALL TESTS PASSED! Harmony integration is ready!")
        print("📝 Next steps:")
        print("   1. Press F5 to launch Extension Development Host")
        print("   2. Configure OpenAI Compatible provider with:")
        print("      - Base URL: http://localhost:8080/v1")
        print("      - Model: gpt-oss")
        print("      - Enable harmony format: ✅")
        print("   3. Test with a harmony-trained GPT-OSS model")
    else:
        print("❌ SOME TESTS FAILED - Check the logs above")
        sys.exit(1)
