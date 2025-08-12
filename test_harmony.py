#!/usr/bin/env python3
"""
Test script to understand OpenAI Harmony library API and functionality
"""

from openai_harmony import (
    load_harmony_encoding,
    HarmonyEncodingName,
    Role,
    Message,
    Conversation,
    DeveloperContent,
    SystemContent,
)

def test_basic_harmony_conversion():
    """Test basic harmony format conversion"""
    print("=== Testing Basic Harmony Format ===")
    
    # Load the harmony encoding for GPT-OSS
    enc = load_harmony_encoding(HarmonyEncodingName.HARMONY_GPT_OSS)
    
    # Create a simple conversation
    convo = Conversation.from_messages([
        Message.from_role_and_content(
            Role.SYSTEM,
            SystemContent.new(),
        ),
        Message.from_role_and_content(
            Role.DEVELOPER,
            DeveloperContent.new().with_instructions("You are a helpful coding assistant. Always explain your reasoning.")
        ),
        Message.from_role_and_content(Role.USER, "Write a simple Python function to add two numbers."),
    ])
    
    # Render conversation for completion
    tokens = enc.render_conversation_for_completion(convo, Role.ASSISTANT)
    print("Rendered tokens:")
    print(tokens)
    print(f"Token count: {len(tokens)}")
    print()
    
    return enc, convo, tokens

def test_tool_calling_harmony():
    """Test harmony format with tool calling"""
    print("=== Testing Harmony Format with Tool Calling ===")
    
    enc = load_harmony_encoding(HarmonyEncodingName.HARMONY_GPT_OSS)
    
    # Create conversation with tool definitions
    system_content = SystemContent.new()
    
    # Developer content with tool definitions
    developer_instructions = """
You are a helpful assistant with access to tools.

# Tools

## functions

namespace functions {

// Read the contents of a file
type read_file = (_: {
    // The path to the file to read
    path: string,
}) => string;

// Write content to a file
type write_file = (_: {
    // The path to the file to write
    path: string,
    // The content to write to the file
    content: string,
}) => void;

} // namespace functions
"""
    
    developer_content = DeveloperContent.new().with_instructions(developer_instructions)
    
    convo = Conversation.from_messages([
        Message.from_role_and_content(Role.SYSTEM, system_content),
        Message.from_role_and_content(Role.DEVELOPER, developer_content),
        Message.from_role_and_content(Role.USER, "Please create a file called 'hello.py' with a simple hello world script."),
    ])
    
    # Render conversation for completion
    tokens = enc.render_conversation_for_completion(convo, Role.ASSISTANT)
    print("Rendered tokens with tools:")
    print(tokens)
    print(f"Token count: {len(tokens)}")
    print()
    
    return enc, convo, tokens

def examine_api_structure():
    """Examine the harmony API structure and available methods"""
    print("=== Examining Harmony API Structure ===")
    
    # Check available encoding names
    print("Available encoding names:")
    for name in dir(HarmonyEncodingName):
        if not name.startswith('_'):
            print(f"  - {name}")
    print()
    
    # Check Role enum values
    print("Available roles:")
    for role in [Role.USER, Role.ASSISTANT, Role.SYSTEM, Role.DEVELOPER, Role.TOOL]:
        print(f"  - {role}")
    print()
    
    # Test encoding methods
    enc = load_harmony_encoding(HarmonyEncodingName.HARMONY_GPT_OSS)
    print("Encoding methods:")
    for method in dir(enc):
        if not method.startswith('_'):
            print(f"  - {method}")
    print()

if __name__ == "__main__":
    try:
        examine_api_structure()
        enc, convo, tokens = test_basic_harmony_conversion()
        test_tool_calling_harmony()
        print("✅ Harmony library tests completed successfully!")
        
    except Exception as e:
        print(f"❌ Error testing harmony library: {e}")
        import traceback
        traceback.print_exc()
