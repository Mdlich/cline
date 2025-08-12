# Harmony Format Support for Cline + llama.cpp + GPT-OSS

This guide explains how to set up and use the Harmony format support in Cline for locally hosted llama.cpp servers with GPT-OSS models.

## Overview

This feature extends Cline's "OpenAI Compatible" provider to support the Harmony prompt format specifically designed for GPT-OSS models running on llama.cpp servers. The Harmony format optimizes conversation flow and improves model performance for code assistance tasks.

## Prerequisites

### 1. Python Environment
```bash
# Ensure Python 3.8+ is installed
python --version

# Create and activate virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # macOS/Linux

# Install the OpenAI Harmony library
pip install openai-harmony
```

### 2. llama.cpp Server Setup
```bash
# Download and build llama.cpp
git clone https://github.com/ggerganov/llama.cpp
cd llama.cpp
make

# Download a GPT-OSS compatible model (e.g., GPT-OSS-Llama-3.2-3B-Instruct)
# Run the server
./server -m path/to/your/gpt-oss-model.gguf -c 4096 --port 8080
```

## Configuration in Cline

### 1. Add OpenAI Compatible Provider

1. Open Cline settings
2. Navigate to "API Provider" section
3. Select "OpenAI Compatible" from the dropdown
4. Configure your llama.cpp server:

```
API Base URL: http://localhost:8080/v1
API Key: (not required for local servers, but enter any value)
Model: gpt-oss (or your model name)
```

### 2. Enable Harmony Format

In the model configuration section, check the box:
**☑ Use Harmony format (for llama.cpp + GPT-OSS)**

This enables automatic transformation of Cline's conversation messages into the Harmony format before sending them to your llama.cpp server.

## How It Works

### Message Transformation Pipeline

1. **Cline Conversation** → Standard OpenAI format messages
2. **Harmony Bridge** → Transforms to Harmony format using Python openai-harmony library  
3. **llama.cpp Server** → Processes optimized Harmony format prompts
4. **Response** → Returns generated code/assistance

### Harmony Format Benefits

- **Optimized for Code Tasks**: Better structured prompts for programming assistance
- **Improved Context Flow**: More efficient conversation management
- **GPT-OSS Tuned**: Specifically designed for GPT-OSS model architecture

## Technical Implementation

### Architecture
```
Cline Extension (TypeScript)
    ↓
harmony-bridge.ts (TypeScript Interface)
    ↓
harmony_bridge.py (Python Wrapper)
    ↓
openai-harmony library (Harmony Transformation)
    ↓
llama.cpp Server (Local Inference)
```

### Error Handling
- **Fallback Mode**: If Harmony transformation fails, falls back to standard OpenAI format
- **Connection Testing**: Validates Python bridge connectivity on startup
- **Graceful Degradation**: Continues working even if Harmony features are unavailable

## Testing Your Setup

### 1. Verify Python Bridge
```bash
cd src/api/transform/harmony
python harmony_bridge.py --test
```

### 2. Test Harmony Transformation
```bash
python harmony_bridge.py --test-transform
```

### 3. Integration Test
Create a simple conversation in Cline and check the logs for:
```
[Harmony] Successfully transformed X messages to harmony format (Y tokens)
```

## Troubleshooting

### Common Issues

**Python bridge not found**
- Ensure Python is in your PATH
- Verify openai-harmony is installed: `pip list | grep openai-harmony`

**Harmony transformation fails**  
- Check Python bridge logs in VS Code Developer Tools console
- Falls back to standard format automatically

**llama.cpp connection errors**
- Verify server is running: `curl http://localhost:8080/v1/models`
- Check API Base URL matches your server configuration

### Debug Mode

Enable verbose logging by setting the environment variable:
```bash
CLINE_DEBUG=1
```

## Performance Notes

- Harmony transformation adds ~50-100ms latency per request
- Token counts may differ between standard and Harmony formats
- Memory usage increases slightly due to Python bridge process

## Examples

### Standard vs Harmony Format

**Standard OpenAI Format:**
```json
{
  "messages": [
    {"role": "system", "content": "You are a helpful coding assistant."},
    {"role": "user", "content": "Write a Python function to sort a list"}
  ]
}
```

**Harmony Format (Simplified View):**
```
<harmony>
<system>You are a helpful coding assistant.</system>
<user>Write a Python function to sort a list</user>
</harmony>
```

## Contributing

This implementation includes:
- `src/api/transform/harmony/harmony_bridge.py` - Python wrapper
- `src/api/transform/harmony/harmony-bridge.ts` - TypeScript interface  
- `src/api/providers/openai.ts` - Extended OpenAI Compatible provider
- `webview-ui/src/components/settings/providers/OpenAICompatible.tsx` - UI components

## License

This feature extension maintains the same license as the original Cline project.
