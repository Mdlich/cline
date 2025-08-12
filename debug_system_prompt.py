#!/usr/bin/env python3
"""
Debug system prompt XML patterns to understand what we need to match
"""
import re
import json

# Sample system prompt content from the system
sample_system_prompt = """You are Cline, a highly skilled software engineer with extensive knowledge in many programming languages, frameworks, design patterns, and best practices.

====

TOOL USE

You have access to a set of tools that are executed upon the user's approval. You can use one tool per message, and will receive the result of that tool use in the user's response. You use tools step-by-step to accomplish a given task, with each tool use informed by the result of the previous tool use.

# Tool Use Formatting

When you use a tool, you must format it as follows:

<tool_name>
<parameter1>value1</parameter1>
<parameter2>value2</parameter2>
</tool_name>

- Tool calls must be wrapped in XML-style tags. The opening tag is <tool_name> and the closing tag is </tool_name>.
- Each parameter must be on its own line, wrapped in XML-style tags.
- Tool names must be exactly as specified in the tool descriptions.
- Always adhere to this format for the tool use to ensure proper parsing and execution.

====

You have access to the following tools:

<execute_command>
Execute a CLI command on the system. Use this when you need to perform file operations, run scripts, install packages, or execute any command-line tools. Be cautious with destructive operations and consider the user's environment.

Required:
- command (string): The command to execute

Optional:
- requires_approval (boolean): Whether to ask for user approval before executing. Defaults to true for potentially destructive operations.

</execute_command>
"""

def test_xml_patterns():
    print("🔍 Testing XML patterns against actual system prompt content...")
    
    # The patterns from the TypeScript code
    xml_patterns = [
        r'# Tool Use Formatting[\s\S]*?Always adhere to this format for the tool use to ensure proper parsing and execution\.',
        r'## Tool Use[\s\S]*?Always use this exact format for tool calls\.',
        r'# XML Tool Use[\s\S]*?</\w+>',
        r'When you need to use a tool[\s\S]*?</\w+>',
        r'<tool_use>[\s\S]*?</tool_use>'
    ]
    
    print(f"System prompt length: {len(sample_system_prompt)}")
    print("\nFirst 200 chars of system prompt:")
    print("="*50)
    print(sample_system_prompt[:200])
    print("="*50)
    
    print("\nTesting each pattern:")
    for i, pattern in enumerate(xml_patterns):
        print(f"\nPattern {i+1}: {pattern}")
        match = re.search(pattern, sample_system_prompt)
        if match:
            print("✅ MATCH FOUND!")
            print(f"Matched content length: {len(match.group(0))}")
            print("First 100 chars of match:")
            print("-" * 30)
            print(match.group(0)[:100])
            print("-" * 30)
        else:
            print("❌ NO MATCH")
    
    # Let's create a better pattern that matches the actual structure
    print("\n🎯 Creating improved pattern...")
    
    # Look for the Tool Use Formatting section specifically
    improved_pattern = r'# Tool Use Formatting[\s\S]*?Always adhere to this format for the tool use to ensure proper parsing and execution\.'
    
    match = re.search(improved_pattern, sample_system_prompt)
    if match:
        print("✅ Improved pattern MATCHES!")
        print(f"Full matched section:\n{match.group(0)}")
    else:
        print("❌ Even improved pattern doesn't match")
        
        # Let's find what the actual section looks like
        print("\n🔍 Searching for actual Tool Use section...")
        tool_use_match = re.search(r'# Tool Use Formatting.*?(?=\n====|\nYou have access to the following tools|\n<\w+>|\Z)', sample_system_prompt, re.DOTALL)
        if tool_use_match:
            print("Found Tool Use section:")
            print("=" * 50)
            print(tool_use_match.group(0))
            print("=" * 50)

if __name__ == "__main__":
    test_xml_patterns()
