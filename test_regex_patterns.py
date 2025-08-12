#!/usr/bin/env python3

"""
Direct test of harmony regex patterns
"""

import re

def test_patterns():
    # Model output WITHOUT <|constrain|> token
    model_output_wrong = """<|start|>assistant<|channel|>commentary to=functions.ask_followup_question json<|message|>{"question":"What programming language and platform would you like to use for the simple tanks game?","options":["JavaScript/HTML5 (web browser)","Python with Pygame (desktop)","Other (please specify)"]}"""
    
    # Correct format WITH <|constrain|> token  
    correct_output = """<|start|>assistant<|channel|>commentary to=functions.ask_followup_question <|constrain|>json<|message|>{"question":"What programming language and platform would you like to use for the simple tanks game?","options":["JavaScript/HTML5 (web browser)","Python with Pygame (desktop)","Other (please specify)"]}"""
    
    patterns = [
        ("Proper harmony format", r'<\|start\|>assistant<\|channel\|>commentary to=functions\.(\w+)\s*<\|constrain\|>json<\|message\|>(.*?)(?:<\|call\|>|$)'),
        ("Almost-correct harmony format", r'<\|start\|>assistant<\|channel\|>commentary to=functions\.(\w+)\s+json<\|message\|>(.*?)(?:<\|call\|>|$)'),
        ("Legacy format", r'<\|start\|>assistant(?:<\|channel\|>\w+)*<\|channel\|>commentary to=(\w+)(?:\s+json)?<\|message\|>(.*?)(?:<\|end\|>|$)')
    ]
    
    test_cases = [
        ("Model output (missing <|constrain|>)", model_output_wrong),
        ("Correct output (with <|constrain|>)", correct_output)
    ]
    
    for case_name, text in test_cases:
        print(f"=== {case_name} ===")
        print(f"Input: {text}")
        print()
        
        for pattern_name, pattern in patterns:
            match = re.search(pattern, text, re.DOTALL)
            if match:
                print(f"✅ {pattern_name} MATCHED!")
                print(f"   Tool name: {match.group(1)}")
                print(f"   Content length: {len(match.group(2))}")
                print(f"   Content preview: {match.group(2)[:100]}...")
                break
            else:
                print(f"❌ {pattern_name} - no match")
        print()

if __name__ == "__main__":
    test_patterns()
