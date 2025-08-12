#!/usr/bin/env python3
"""
Test if harmony format is being applied in the current VS Code extension context
"""
import os
import json

def check_harmony_status():
    """Check if harmony format should be active based on current configuration"""
    print("🔍 CHECKING HARMONY FORMAT STATUS")
    print("=" * 50)
    
    # Check if we're in the right directory
    current_dir = os.getcwd()
    print(f"📁 Current directory: {current_dir}")
    
    # Check if extension files exist
    extension_files = [
        "src/api/providers/openai.ts",
        "src/api/transform/harmony/harmony_bridge.py",
        "webview-ui/src/components/settings/providers/OpenAICompatible.tsx"
    ]
    
    print("\n📂 Extension files status:")
    for file in extension_files:
        exists = os.path.exists(file)
        status = "✅ EXISTS" if exists else "❌ MISSING"
        print(f"   {status}: {file}")
    
    # Check if Python harmony bridge works
    print("\n🐍 Python harmony bridge test:")
    try:
        import sys
        sys.path.append("src/api/transform/harmony")
        from harmony_bridge import HarmonyBridge
        
        bridge = HarmonyBridge()
        print("✅ Harmony bridge imports successfully")
        
        # Test transformation
        test_system_prompt = "You are a helpful assistant"
        test_messages = [{"role": "user", "content": "Hello"}]
        
        result = bridge.transform_messages(test_system_prompt, test_messages)
        if result and result.get('success'):
            print("✅ Harmony transformation working")
            print(f"   Generated {len(result.get('content', '').split())} tokens")
        else:
            print("❌ Harmony transformation failed")
            print(f"   Error: {result.get('error', 'Unknown error')}")
            
    except Exception as e:
        print(f"❌ Python harmony bridge error: {str(e)}")
    
    # Check VS Code extension logging
    print("\n📋 IMPORTANT CONFIGURATION NOTES:")
    print("=" * 50)
    print("To verify harmony format is active:")
    print("1. Open VS Code settings")
    print("2. Go to OpenAI Compatible provider")
    print("3. Check '☑ Use Harmony format (for llama.cpp + GPT-OSS)'")
    print("4. Look for these log messages in VS Code Developer Tools:")
    print("   - 'Transforming system prompt for harmony format...'")
    print("   - 'Harmony format setup successful'")
    print("\nIf system prompt still shows XML instead of Harmony:")
    print("❌ The checkbox is NOT checked in VS Code settings")
    print("✅ Check the checkbox to enable harmony format")

if __name__ == "__main__":
    check_harmony_status()
