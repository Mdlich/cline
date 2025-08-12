#!/usr/bin/env python3
"""
Show a sample of the actual model response to see the harmony format in action.
"""

import requests
import json
import sys

LLAMA_SERVER_URL = "http://localhost:8080"

def create_harmony_system_prompt() -> str:
    """Create the system prompt with harmony format instructions."""
    return '''You are Cline, a highly skilled software engineer with extensive knowledge in many programming languages, frameworks, design patterns, and best practices.

====

TOOL USE

You have access to a set of tools that are executed upon the user's approval. You can use one tool per message, and will receive the result of that tool use in the user's response. You use tools step-by-step to accomplish a given task, with each tool use informed by the result of the previous tool use.

# Tool Use Formatting

Tool use is formatted using the harmony format. When you need to use a tool, respond with the following EXACT structure:

<|start|>assistant<|channel|>commentary to=functions.TOOL_NAME <|constrain|>json<|message|>{"parameter1": "value1", "parameter2": "value2"}<|call|>

*** ABSOLUTELY CRITICAL FORMAT REQUIREMENTS ***
1. Tool calls MUST use: to=functions.TOOL_NAME (with "functions." prefix - THIS IS MANDATORY)
2. MUST include the EXACT sequence: <|constrain|>json<|message|> (the <|constrain|> token is REQUIRED - DO NOT OMIT!)
3. MUST end with: <|call|> (NOT <|end|>)
4. Tool calls MUST go to the commentary channel

EXACT format template (COPY EXACTLY):
<|start|>assistant<|channel|>commentary to=functions.TOOL_NAME <|constrain|>json<|message|>{JSON_PARAMETERS}<|call|>

The TOOL_NAME must be EXACTLY one of these names:
- ask_followup_question

Examples with EXACT correct harmony format (NOTE THE <|constrain|> TOKEN IN EACH):

<|start|>assistant<|channel|>commentary to=functions.ask_followup_question <|constrain|>json<|message|>{"question": "What programming language would you prefer?", "options": ["JavaScript", "Python", "TypeScript"]}<|call|>

REMEMBER: ALWAYS include the <|constrain|> token between the function name and json! Without it, tool calls will fail completely!

# Tools

## ask_followup_question
Description: Ask the user a question to gather additional information needed to complete the task. This tool should be used when you encounter ambiguities, need clarification, or require more details to proceed effectively. You SHOULD use this tool when the user's request is vague or when you need more information to provide a helpful response.
Parameters:
- question: (required) The question to ask the user. This should be a clear, specific question that addresses the information you need.
- options: (optional) An array of 2-5 options for the user to choose from. Each option should be a string describing a possible answer.

====

IMPORTANT: When a user asks for help with something that could be done in multiple ways, you should ALWAYS use the ask_followup_question tool to gather more specific information before proceeding. This ensures you provide the most helpful and relevant response.'''

def main():
    system_prompt = create_harmony_system_prompt()
    user_message = "I want to build a simple tanks game."
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message}
    ]
    
    payload = {
        "messages": messages,
        "temperature": 0.3,
        "max_tokens": 1024,
        "stream": False
    }
    
    print("=== Sample Harmony Format Response ===\n")
    print(f"User Message: {user_message}")
    print("Sending request to server...\n")
    
    response = requests.post(
        f"{LLAMA_SERVER_URL}/v1/chat/completions",
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=60
    )
    
    if response.status_code == 200:
        chat_response = response.json()
        assistant_response = chat_response.get("choices", [{}])[0].get("message", {}).get("content", "")
        
        print("Raw Model Response:")
        print("=" * 80)
        print(assistant_response)
        print("=" * 80)
        print()
        
        # Analyze the format
        print("Format Analysis:")
        print(f"- Contains <|start|>: {'✅' if '<|start|>' in assistant_response else '❌'}")
        print(f"- Contains <|channel|>: {'✅' if '<|channel|>' in assistant_response else '❌'}")
        print(f"- Contains to=functions.: {'✅' if 'to=functions.' in assistant_response else '❌'}")
        print(f"- Contains <|constrain|>: {'✅' if '<|constrain|>' in assistant_response else '❌'}")
        print(f"- Contains json<|message|>: {'✅' if 'json<|message|>' in assistant_response else '❌'}")
        print(f"- Contains <|call|>: {'✅' if '<|call|>' in assistant_response else '❌'}")
        
        # Check what format it's actually using
        if '<|constrain|>' in assistant_response:
            print("\n🎉 Model is using CORRECT harmony format!")
        elif 'to=functions.' in assistant_response and 'json<|message|>' in assistant_response:
            print("\n⚠️ Model is using almost-correct harmony format (missing <|constrain|> token)")
        else:
            print("\n❓ Model is using unexpected format")
            
    else:
        print(f"Error: {response.status_code} - {response.text}")

if __name__ == "__main__":
    main()
