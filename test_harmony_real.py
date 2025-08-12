import sys
import os

# Add the project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(project_root, 'src', 'api', 'transform', 'harmony'))

from harmony_bridge import HarmonyBridge

bridge = HarmonyBridge()

# Test the exact response from your screenshot
test_response = '''<|channel|>analysis<|message|>The user wants to "build a tanks game". We are in PLAN MODE. We need to gather information: what kind of tanks game? 2D? 3D? Browser? Desktop? Language? The environment is Windows 11, current directory c:/Dev/AI/Test, no files. We need to ask clarifying questions: platform, language, scope, features, assets, etc. Also ask if they want to create a new project or integrate into existing. Also ask about target environment: Windows, cross-platform. Also ask about graphics: 2D or 3D. Also ask about time constraints. Also ask if they want to use any existing assets.

We should ask follow-up question with options maybe. Let's ask: "What type of tanks game would you like to build? 2D top-down shooter, 3D tank battle, Browser-based (HTML5/JS), Desktop (C#/Unity), Mobile (Android/iOS)!" Also ask about language/framework: Unity, Godot, Phaser, Pygame, etc. Also ask about assets: do you have sprites/models? Also ask about multiplayer? Let's ask a few questions.

We should use ask_followup_question tool.<|start|>assistant<|channel|>commentary to=ask_followup_question json<|message|>{"question":"What type of tanks game would you like to build?","options":["2D top-down shooter","3D tank battle","Browser-based","Desktop","Other"]}'''

result = bridge.extract_tool_calls(test_response)
print('Extract tool calls result:')
print(result)
print()

# Also test the parse result directly
parse_result = bridge.parse_harmony_response(test_response)
print('Parse harmony response result:')
print(parse_result)
