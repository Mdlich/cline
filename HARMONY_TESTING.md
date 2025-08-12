# Harmony Format Support Testing

## Issue Resolution Summary

### Problem
The Cline VS Code extension was getting stuck in loops when using harmony format responses from GPT-OSS models hosted via llama.cpp. The models were outputting harmony format like `<|channel|>analysis<|message|>content`, but the extension's parsing logic was expecting `<|start|>assistant<|channel|>commentary to=tool_name` format.

### Solution Implemented
Updated `src/api/transform/harmony/harmony_bridge.py` to handle the actual harmony format:

1. **New Primary Parsing**: Added regex pattern `<\|channel\|>(\w+)<\|message\|>(.*?)$` to detect direct channel patterns
2. **Channel-to-Tool Mapping**: Map common channels (`analysis`, `commentary`, `thinking`, etc.) to appropriate tool calls
3. **Question Extraction**: Extract questions from content using multiple patterns
4. **Fallback Support**: Maintain backward compatibility with original `<|start|>assistant` format

### Testing Results
```python
# Input: '<|channel|>analysis<|message|>We need to plan building a simple Tetris game. What technology stack would you prefer to use?'
# Output: 
{
  "success": True,
  "result": {
    "has_tool_call": True,
    "tool_name": "ask_followup_question", 
    "xml_format": "<ask_followup_question>\n<question>What technology stack would you prefer to use?</question>\n<options>['Web (JavaScript/HTML/CSS)', 'Python (Pygame)', 'Other (please specify)']</options>\n</ask_followup_question>",
    "parameters": {
      "question": "What technology stack would you prefer to use?",
      "options": ["Web (JavaScript/HTML/CSS)", "Python (Pygame)", "Other (please specify)"]
    }
  }
}
```

## Configuration Steps

### 1. Provider Setup
In VS Code settings, add:
```json
{
  "claude-dev.apiProvider": "openai-compatible",
  "claude-dev.openaiCompatibleEndpoint": "http://localhost:8080/v1",
  "claude-dev.openaiCompatibleModel": "gpt-oss",
  "claude-dev.openaiCompatibleHarmonyBridge": true
}
```

### 2. llama.cpp Server
Start your llama.cpp server with GPT-OSS model:
```bash
./llama-server --model path/to/gpt-oss-model.gguf --port 8080 --ctx-size 8192 --n-predict 2048
```

### 3. Extension Usage
- Open Cline via Command Palette: `Cline: Open Cline`
- The extension will now properly convert harmony format responses to tool calls
- No more infinite loops with raw harmony format display

## Technical Implementation Details

### Key Files Modified
- `src/api/transform/harmony/harmony_bridge.py`: Core parsing logic
- `src/api/transform/harmony/harmony-bridge.ts`: TypeScript bridge with lazy initialization
- `src/api/providers/openai.ts`: Integrated harmony transformation in streaming

### Parsing Flow
1. **Input**: Raw harmony format from model
2. **Detection**: Regex matches `<|channel|>channel_name<|message|>content`
3. **Mapping**: Channel name mapped to appropriate tool (usually `ask_followup_question`)
4. **Extraction**: Question and options extracted from content
5. **Conversion**: Converted to XML format for Cline's tool system
6. **Output**: Proper tool call execution instead of raw harmony display

This fix resolves the core issue where harmony format models would output raw channel content instead of executing proper tool calls, eliminating the loop behavior.
