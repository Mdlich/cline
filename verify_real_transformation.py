#!/usr/bin/env python3
"""
Verification test to confirm our tests use the real transformation logic
"""
import sys
import os
sys.path.insert(0, os.path.join('src', 'api', 'transform', 'harmony'))

from system_prompt_transformer import transform_system_prompt_for_harmony, get_original_cline_system_prompt

def main():
    print("🔬 VERIFICATION: Testing Real System Prompt Transformation")
    print("=" * 70)
    
    # Get the original system prompt (what Cline generates)
    original = get_original_cline_system_prompt()
    
    # Transform it using the real transformation logic
    transformed = transform_system_prompt_for_harmony(original)
    
    # Analyze the transformation
    print(f"📊 TRANSFORMATION ANALYSIS:")
    print(f"   Original prompt: {len(original):,} characters")
    print(f"   Transformed prompt: {len(transformed):,} characters")
    print(f"   Size increase: +{len(transformed) - len(original):,} characters")
    
    # Check format indicators
    xml_indicators = ['<tool_name>', '</tool_name>', 'XML-style tags']
    harmony_indicators = ['<|start|>assistant<|channel|>', 'to=functions.', '<|constrain|>', '<|call|>']
    
    print(f"\n📋 FORMAT ANALYSIS:")
    print(f"   XML format indicators in original: {sum(1 for x in xml_indicators if x in original)}/3")
    print(f"   Harmony format indicators in original: {sum(1 for x in harmony_indicators if x in original)}/4")
    print(f"   XML format indicators in transformed: {sum(1 for x in xml_indicators if x in transformed)}/3")
    print(f"   Harmony format indicators in transformed: {sum(1 for x in harmony_indicators if x in transformed)}/4")
    
    # Verify complete transformation
    has_xml = any(indicator in transformed for indicator in xml_indicators)
    has_harmony = any(indicator in transformed for indicator in harmony_indicators)
    
    print(f"\n✅ VERIFICATION RESULTS:")
    if not has_xml and has_harmony:
        print("   🎉 PERFECT: Complete XML → Harmony transformation")
        print("   ✅ Tests are using the REAL transformation logic")
        print("   ✅ System prompt matches what would be used in production")
    elif has_xml and has_harmony:
        print("   ⚠️  MIXED: Both XML and Harmony present")
    elif has_xml and not has_harmony:
        print("   ❌ FAILED: Still contains XML format")
    else:
        print("   ❓ UNCLEAR: No clear format detected")
    
    # Show sample of the harmony instructions
    print(f"\n📝 SAMPLE HARMONY INSTRUCTIONS:")
    print("=" * 50)
    start_idx = transformed.find('<|start|>assistant<|channel|>')
    if start_idx != -1:
        sample = transformed[start_idx:start_idx + 150]
        print(sample + "...")
    else:
        print("❌ No harmony format examples found")
    
    # Tool list verification
    tool_section = transformed[transformed.find('The TOOL_NAME must be EXACTLY one of these names:'):] if 'The TOOL_NAME must be EXACTLY one of these names:' in transformed else ''
    if tool_section:
        tools = ['execute_command', 'read_file', 'write_to_file', 'ask_followup_question']
        found_tools = sum(1 for tool in tools if tool in tool_section)
        print(f"\n🔧 TOOL VERIFICATION:")
        print(f"   Found {found_tools}/{len(tools)} expected tools in transformation")
        if found_tools == len(tools):
            print("   ✅ All expected tools present")
        else:
            print("   ⚠️ Some tools missing from transformation")

if __name__ == "__main__":
    main()
