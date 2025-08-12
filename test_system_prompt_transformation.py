#!/usr/bin/env python3
"""
Test system prompt transformation for harmony format compatibility
"""
import re

def transform_system_prompt_for_harmony(system_prompt):
    """Python version of the TypeScript transformation for testing"""
    
    harmony_tool_instructions = """# Tool Use Formatting

Tool use is formatted using the harmony format. When you need to use a tool, respond with the following EXACT structure:

<|start|>assistant<|channel|>commentary to=functions.TOOL_NAME <|constrain|>json<|message|>{"parameter1": "value1", "parameter2": "value2"}<|call|>

*** ABSOLUTELY CRITICAL FORMAT REQUIREMENTS ***
1. Tool calls MUST use: to=functions.TOOL_NAME (with "functions." prefix - THIS IS MANDATORY)
2. MUST include the EXACT sequence: <|constrain|>json<|message|> (the <|constrain|> token is REQUIRED - DO NOT OMIT!)
3. MUST end with: <|call|> (NOT <|end|>)
4. Tool calls MUST go to the commentary channel

*** WRONG FORMAT (DO NOT USE) ***:
to=functions.ask_followup_question json<|message|>
❌ Missing <|constrain|> token - this will BREAK the system!

*** CORRECT FORMAT (ALWAYS USE) ***:
to=functions.ask_followup_question <|constrain|>json<|message|>
✅ Includes required <|constrain|> token

EXACT format template (COPY EXACTLY):
<|start|>assistant<|channel|>commentary to=functions.TOOL_NAME <|constrain|>json<|message|>{JSON_PARAMETERS}<|call|>

The TOOL_NAME must be EXACTLY one of these names:
- execute_command
- read_file
- write_to_file
- replace_in_file
- search_files
- list_files
- list_code_definition_names
- browser_action
- use_mcp_tool
- access_mcp_resource
- ask_followup_question
- plan_mode_respond
- load_mcp_documentation
- attempt_completion
- new_task
- condense
- report_bug
- new_rule
- web_fetch

Examples with EXACT correct harmony format (NOTE THE <|constrain|> TOKEN IN EACH):

<|start|>assistant<|channel|>commentary to=functions.read_file <|constrain|>json<|message|>{"path": "src/main.js"}<|call|>

<|start|>assistant<|channel|>commentary to=functions.write_to_file <|constrain|>json<|message|>{"path": "index.html", "content": "<html></html>"}<|call|>

<|start|>assistant<|channel|>commentary to=functions.ask_followup_question <|constrain|>json<|message|>{"question": "What programming language would you prefer?", "options": ["JavaScript", "Python", "TypeScript"]}<|call|>

<|start|>assistant<|channel|>commentary to=functions.execute_command <|constrain|>json<|message|>{"command": "npm install", "requires_approval": false}<|call|>

REMEMBER: ALWAYS include the <|constrain|> token between the function name and json! Without it, tool calls will fail completely!"""

    # XML patterns from TypeScript code
    xml_patterns = [
        r'# Tool Use Formatting[\s\S]*?Always adhere to this format for the tool use to ensure proper parsing and execution\.',
        r'## Tool Use[\s\S]*?Always use this exact format for tool calls\.',
        r'# XML Tool Use[\s\S]*?</\w+>',
        r'When you need to use a tool[\s\S]*?</\w+>',
        r'<tool_use>[\s\S]*?</tool_use>'
    ]
    
    transformed_prompt = system_prompt
    matched = False
    
    for i, pattern in enumerate(xml_patterns):
        if re.search(pattern, system_prompt):
            transformed_prompt = re.sub(pattern, harmony_tool_instructions, system_prompt)
            matched = True
            print(f"✅ Transformation applied using pattern {i+1}")
            break
    
    if not matched:
        print("⚠️ No XML pattern matched - appending harmony instructions")
        transformed_prompt = system_prompt + "\n\n" + harmony_tool_instructions
    
    return transformed_prompt

def analyze_conflicts(prompt):
    """Analyze a system prompt for conflicting XML/Harmony instructions"""
    
    print("=== System Prompt Analysis ===")
    print(f"Prompt length: {len(prompt)}")
    
    # Check for XML-related content
    xml_indicators = [
        r'<tool_name>',
        r'</tool_name>',
        r'XML-style tags',
        r'<parameter',
        r'Always adhere to this format'
    ]
    
    # Check for Harmony-related content
    harmony_indicators = [
        r'<\|start\|>assistant<\|channel\|>',
        r'to=functions\.',
        r'<\|constrain\|>',
        r'<\|call\|>',
        r'harmony format'
    ]
    
    xml_found = []
    harmony_found = []
    
    for indicator in xml_indicators:
        if re.search(indicator, prompt):
            xml_found.append(indicator)
    
    for indicator in harmony_indicators:
        if re.search(indicator, prompt):
            harmony_found.append(indicator)
    
    print(f"\n🔍 XML-related content found: {len(xml_found)}")
    for item in xml_found:
        print(f"  ⚠️ {item}")
    
    print(f"\n🔍 Harmony-related content found: {len(harmony_found)}")
    for item in harmony_found:
        print(f"  ✅ {item}")
    
    print(f"\n📊 Analysis Summary:")
    print(f"- Contains XML instructions: {'✅ YES' if xml_found else '❌ NO'}")
    print(f"- Contains Harmony instructions: {'✅ YES' if harmony_found else '❌ NO'}")
    
    if xml_found and harmony_found:
        print("⚠️ CONFLICT: Both XML and Harmony instructions present - may confuse model")
    elif xml_found and not harmony_found:
        print("⚠️ ISSUE: Only XML instructions present (Harmony transformation may have failed)")
    elif harmony_found and not xml_found:
        print("✅ GOOD: Only Harmony instructions present")
    else:
        print("❓ UNCLEAR: No clear tool formatting instructions found")
    
    return xml_found, harmony_found

def main():
    """Test the system prompt transformation process"""
    
    # Sample system prompt (like what Cline would generate)
    original_system_prompt = """You are Cline, a highly skilled software engineer with extensive knowledge in many programming languages, frameworks, design patterns, and best practices.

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
Execute a CLI command on the system.
</execute_command>
"""
    
    print("🔄 TESTING SYSTEM PROMPT TRANSFORMATION")
    print("=" * 60)
    
    print("\n1️⃣ ORIGINAL SYSTEM PROMPT:")
    xml_orig, harmony_orig = analyze_conflicts(original_system_prompt)
    
    print("\n" + "=" * 60)
    print("🔄 APPLYING TRANSFORMATION...")
    
    # Apply the transformation
    transformed_prompt = transform_system_prompt_for_harmony(original_system_prompt)
    
    print("\n2️⃣ TRANSFORMED SYSTEM PROMPT:")
    xml_trans, harmony_trans = analyze_conflicts(transformed_prompt)
    
    print("\n" + "=" * 60)
    print("📋 TRANSFORMATION SUMMARY:")
    print(f"- XML elements removed: {len(xml_orig) - len(xml_trans)}")
    print(f"- Harmony elements added: {len(harmony_trans) - len(harmony_orig)}")
    
    if not xml_trans and harmony_trans:
        print("✅ SUCCESS: Clean harmony-only system prompt!")
    elif xml_trans and harmony_trans:
        print("⚠️ WARNING: Mixed instructions may confuse model")
    else:
        print("❌ FAILURE: Transformation incomplete")
    
    # Show sample of transformed content
    if harmony_trans:
        print("\n📝 SAMPLE OF HARMONY INSTRUCTIONS:")
        print("=" * 50)
        harmony_start = transformed_prompt.find('<|start|>assistant')
        if harmony_start != -1:
            sample = transformed_prompt[harmony_start:harmony_start + 200]
            print(sample + "...")

if __name__ == "__main__":
    main()
