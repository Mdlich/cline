#!/usr/bin/env python3
"""Test tool call extraction from harmony format"""

import subprocess
import sys
import json

def test_tool_extraction():
    test_response = '<|start|>assistant<|channel|>commentary to=ask_followup_question json<|message|>{"question":"What programming language would you like to use for the Tetris game?","options":["Web (JavaScript/HTML/CSS)","Python (Pygame)","Other (please specify)"]}'
    
    try:
        result = subprocess.run([
            sys.executable, 
            'src/api/transform/harmony/harmony_bridge.py'
        ], input=json.dumps({
            'command': 'extract_tool_calls',
            'data': {'response': test_response}
        }), text=True, capture_output=True, timeout=10)
        
        print('🔄 Tool Call Extraction Test')
        print('=' * 50)
        print('STDOUT:', result.stdout)
        if result.stderr:
            print('STDERR:', result.stderr)
        print('Return code:', result.returncode)
        
        if result.returncode == 0:
            try:
                response_data = json.loads(result.stdout)
                if response_data.get('success'):
                    print('✅ Tool extraction successful!')
                    if 'xml_format' in response_data.get('result', {}):
                        print('📝 XML Format:', response_data['result']['xml_format'])
                else:
                    print('❌ Tool extraction failed:', response_data.get('error'))
            except json.JSONDecodeError as e:
                print('❌ JSON decode error:', e)
        else:
            print('❌ Process failed')
            
    except Exception as e:
        print('❌ Exception:', e)

if __name__ == '__main__':
    test_tool_extraction()
