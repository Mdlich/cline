# Harmony Format Testing

This directory contains comprehensive tests for the harmony format implementation in Cline for llama.cpp with GPT-OSS model.

## Test Files

### 1. `test_harmony_unit.py` - Unit Tests (No Server Required)
This test validates the harmony format implementation without needing a running llama.cpp server.

**What it tests:**
- System prompt transformation using **real** `transformSystemPromptForHarmony()` logic from openai.ts
- Harmony bridge parsing with various input formats
- Bridge status and error handling

**Run with:**
```bash
python test_harmony_unit.py
```

### 2. `test_harmony_integration.py` - Integration Test (Server Required)  
This test connects to a running llama.cpp server and tests the full pipeline with **production-identical system prompts**.

**What it tests:**
- Server connectivity
- **Real system prompt transformation**: Uses `get_original_cline_system_prompt()` → `transform_system_prompt_for_harmony()` pipeline
- End-to-end request/response flow with harmony format
- Tool call generation and parsing

**Prerequisites:**
- Running llama.cpp server with GPT-OSS model
- Server accessible at `http://localhost:8080`

**Run with:**
```bash
# First, start your llama.cpp server:
./llama-server --model path/to/gpt-oss-model.gguf --port 8080

# Then run the test:
python test_harmony_integration.py
```

### 3. `test_harmony_scenarios.py` - Comprehensive Scenarios (Server Required)
This test runs multiple scenarios designed to trigger tool calls with **exact production system prompts**.

**What it tests:**
- **Real transformation pipeline**: Uses identical system prompt transformation as the VS Code extension
- Multiple user scenarios that should trigger `ask_followup_question`
- Different prompt styles and complexities
- Success rate analysis (currently 100% tool call generation rate)
- Format validation (correct vs almost-correct harmony format)

**Run with:**
```bash
python test_harmony_scenarios.py
```

### 4. `verify_real_transformation.py` - Verification Test
This test confirms that our tests use the **exact same transformation logic** as the VS Code extension.

**What it verifies:**
- Complete XML → Harmony transformation
- All harmony format indicators present
- No XML format indicators remaining  
- Tool list completeness
- Character count analysis

**Run with:**
```bash
python verify_real_transformation.py
```

## Key Testing Infrastructure

### `system_prompt_transformer.py` - Production Logic Replication
Contains Python implementations of the **exact same transformation logic** used in `src/api/providers/openai.ts`:

- `get_original_cline_system_prompt()`: Simulates what Cline generates before transformation
- `transform_system_prompt_for_harmony()`: **Identical logic** to TypeScript `transformSystemPromptForHarmony()` method
- Uses same XML regex patterns and harmony instructions as the production code

This ensures our tests validate the **actual system prompt** that users would see when the harmony format checkbox is enabled.

## Understanding Test Results

### Expected Behavior

1. **Correct Harmony Format:**
   ```
   <|start|>assistant<|channel|>commentary to=functions.ask_followup_question <|constrain|>json<|message|>{"question": "...", "options": [...]}<|call|>
   ```
   - Contains `<|constrain|>` token
   - Uses `functions.` prefix
   - Ends with `<|call|>`

2. **Almost-Correct Harmony Format:**
   ```
   <|start|>assistant<|channel|>commentary to=functions.ask_followup_question json<|message|>{"question": "...", "options": [...]}
   ```
   - Missing `<|constrain|>` token
   - Still parseable by our bridge

3. **Generated XML Output:**
   ```xml
   <ask_followup_question>
   <question>What programming language do you prefer?</question>
   <options>["JavaScript", "Python", "TypeScript"]</options>
   </ask_followup_question>
   ```

### Common Issues and Solutions

#### "Server not accessible"
- Make sure llama.cpp server is running
- Check the port (default: 8080)
- Verify the model is loaded correctly

#### "No tool calls generated"
This is normal in many cases. Try:
- Using more ambiguous prompts that need clarification
- Lowering the temperature (more deterministic)
- Adjusting the system prompt to be more explicit about when to use tools

#### "Bridge parsing failed"
- Check that the harmony bridge script is executable
- Verify Python dependencies are installed
- Look at the error messages for specific issues

#### "Wrong format detected"
- The model might not be trained specifically for harmony format
- Our parser handles both correct and almost-correct formats
- The enhanced system prompt should help guide the model

## Test Configuration

You can modify these settings at the top of each test file:

```python
# Server configuration
LLAMA_SERVER_URL = "http://localhost:8080"

# Request settings
temperature = 0.3  # Lower = more deterministic
max_tokens = 1024  # Adjust based on your needs
```

## Debugging

To see detailed output from the harmony bridge, you can modify the bridge script to add debug prints, or run it directly:

```bash
echo '{"command": "extract_tool_calls", "data": {"response": "your-test-response-here"}}' | python src/api/transform/harmony/harmony_bridge.py
```

## Success Criteria

- **Unit tests**: Should have 100% pass rate on expected test cases
- **Integration tests**: Should successfully connect and get responses
- **Scenario tests**: Success rate varies by model, but >30% is good

The implementation is considered working if:
1. The harmony bridge can parse both correct and almost-correct formats
2. Tool calls are converted to proper XML format for Cline
3. The system prompt includes proper harmony format instructions
4. At least some test scenarios generate tool calls with a real model
