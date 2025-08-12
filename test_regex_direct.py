#!/usr/bin/env python3

import re

# Exact text from user's screenshot
model_output = """<|start|>assistant<|channel|>commentary to=functions.ask_followup_question json<|message|>{"question":"What programming language and platform would you like to use for the simple tanks game? For example, JavaScript/HTML5 for a web browser, Python with Pygame for a desktop app, or another language of your choice. Also, do you have any specific features or constraints in mind (e.g., number of tanks, controls, graphics, physics, target platform, existing assets)?","options":["JavaScript/HTML5 (web browser)","Python with Pygame (desktop)","Other (please specify)"]}"""

print("=== Direct Regex Test ===")
print(f"Input length: {len(model_output)}")
print(f"Input first 200 chars: {model_output[:200]}")
print()

# Test the almost-correct harmony format pattern
pattern = r'<\|start\|>assistant<\|channel\|>commentary to=functions\.(\w+)\s+json<\|message\|>(.*?)(?:<\|call\|>|$)'
match = re.search(pattern, model_output, re.DOTALL)

if match:
    print("✅ MATCH FOUND!")
    print(f"Tool name: {match.group(1)}")
    print(f"Content length: {len(match.group(2))}")
    print(f"Content: {match.group(2)[:100]}...")
else:
    print("❌ NO MATCH")
    
    # Let's debug step by step
    print("Testing individual components:")
    
    # Test if <|start|> is there
    if '<|start|>' in model_output:
        print("✓ <|start|> found")
    else:
        print("✗ <|start|> NOT found")
        
    # Test if assistant<|channel|>commentary is there
    if 'assistant<|channel|>commentary' in model_output:
        print("✓ assistant<|channel|>commentary found")
    else:
        print("✗ assistant<|channel|>commentary NOT found")
        
    # Test if to=functions. is there
    if 'to=functions.' in model_output:
        print("✓ to=functions. found")
    else:
        print("✗ to=functions. NOT found")
        
    # Test if json<|message|> is there
    if 'json<|message|>' in model_output:
        print("✓ json<|message|> found")
    else:
        print("✗ json<|message|> NOT found")
        
    # Let's try a simplified pattern
    simple_pattern = r'to=functions\.(\w+)'
    simple_match = re.search(simple_pattern, model_output)
    if simple_match:
        print(f"✓ Simple pattern matched: {simple_match.group(1)}")
    else:
        print("✗ Even simple pattern failed")
        
    # Let's see what we actually have around the functions part
    functions_index = model_output.find('to=functions.')
    if functions_index != -1:
        print(f"Found 'to=functions.' at index {functions_index}")
        print(f"Context: ...{model_output[functions_index-10:functions_index+50]}...")
