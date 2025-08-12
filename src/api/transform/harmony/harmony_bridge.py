#!/usr/bin/env python3
"""
OpenAI Harmony Format Bridge Script

This script provides a bridge between TypeScript and the OpenAI Harmony library.
It accepts JSON input via stdin and outputs JSON via stdout.

Commands supported:
- transform_to_harmony: Convert standard messages to harmony format
- transform_from_harmony: Parse harmony format back to standard messages
- get_token_count: Count tokens in harmony format
- validate_harmony: Validate harmony format structure

Communication Protocol:
Input: JSON object with "command", "data", and optional "config"
Output: JSON object with "success", "result" or "error"
"""

import sys
import json
import traceback
from typing import Dict, List, Any, Optional, Union
from dataclasses import asdict

try:
    from openai_harmony import (
        load_harmony_encoding,
        HarmonyEncoding,
        HarmonyEncodingName,
        Role,
        Message,
        Conversation,
        Content,
        TextContent,
        SystemContent,
        DeveloperContent,
    )
    HARMONY_AVAILABLE = True
except ImportError as e:
    HARMONY_AVAILABLE = False
    IMPORT_ERROR = str(e)

class HarmonyBridge:
    def __init__(self):
        self.encoding = None
        if HARMONY_AVAILABLE:
            try:
                self.encoding = load_harmony_encoding(HarmonyEncodingName.HARMONY_GPT_OSS)
            except Exception as e:
                self.encoding = None
                self.encoding_error = str(e)

    def _create_role_from_string(self, role_str: str) -> Role:
        """Convert string role to harmony Role enum"""
        role_mapping = {
            "user": Role.USER,
            "assistant": Role.ASSISTANT, 
            "system": Role.SYSTEM,
            "developer": Role.DEVELOPER,
            "tool": Role.TOOL
        }
        
        role_lower = role_str.lower()
        if role_lower in role_mapping:
            return role_mapping[role_lower]
        else:
            raise ValueError(f"Unknown role: {role_str}")

    def _create_content_from_data(self, role: Role, content_data: Any) -> Any:
        """Create appropriate content object based on role and data"""
        if role == Role.SYSTEM:
            if isinstance(content_data, dict):
                # Handle system content with custom instructions
                system_content = SystemContent.new()
                return system_content
            else:
                # Simple system content
                return SystemContent.new()
        
        elif role == Role.DEVELOPER:
            if isinstance(content_data, dict) and "instructions" in content_data:
                return DeveloperContent.new().with_instructions(content_data["instructions"])
            elif isinstance(content_data, str):
                return DeveloperContent.new().with_instructions(content_data)
            else:
                return DeveloperContent.new()
        
        else:
            # For user, assistant, tool roles, return content as-is
            return content_data

    def transform_to_harmony(self, messages: List[Dict[str, Any]], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Transform standard messages to harmony format tokens"""
        if not self.encoding:
            return {
                "success": False,
                "error": "Harmony encoding not available" + (f": {self.encoding_error}" if hasattr(self, 'encoding_error') else "")
            }

        try:
            # Convert messages to harmony format
            harmony_messages = []
            
            for msg in messages:
                role_str = msg.get("role", "user")
                content = msg.get("content", "")
                
                # Create harmony role
                harmony_role = self._create_role_from_string(role_str)
                
                # Create appropriate content object
                harmony_content = self._create_content_from_data(harmony_role, content)
                
                # Create harmony message
                harmony_message = Message.from_role_and_content(harmony_role, harmony_content)
                harmony_messages.append(harmony_message)
            
            # Create conversation
            conversation = Conversation.from_messages(harmony_messages)
            
            # Render to tokens for assistant completion
            tokens = self.encoding.render_conversation_for_completion(conversation, Role.ASSISTANT)
            
            # For now, we'll just return the tokens. The issue might be in how we're using them
            # in the TypeScript side. Harmony format is meant to provide better prompts,
            # not necessarily to be decoded back to text.
            return {
                "success": True,
                "result": {
                    "tokens": tokens,
                    "token_count": len(tokens),
                    "harmony_format": True
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Error transforming to harmony: {str(e)}",
                "traceback": traceback.format_exc()
            }

    def transform_from_harmony(self, tokens: List[int], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Parse harmony format tokens back to standard messages"""
        if not self.encoding:
            return {
                "success": False,
                "error": "Harmony encoding not available"
            }

        try:
            # Parse tokens back to messages
            parsed_messages = self.encoding.parse_messages_from_completion_tokens(
                tokens, 
                role=Role.ASSISTANT
            )
            
            # Convert back to standard format
            standard_messages = []
            for msg in parsed_messages:
                # Convert harmony message back to dict
                standard_msg = {
                    "role": str(msg.author.role).lower(),
                    "content": str(msg.content) if hasattr(msg, 'content') else ""
                }
                standard_messages.append(standard_msg)
            
            return {
                "success": True,
                "result": {
                    "messages": standard_messages,
                    "message_count": len(standard_messages)
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Error parsing harmony format: {str(e)}",
                "traceback": traceback.format_exc()
            }

    def get_token_count(self, messages: List[Dict[str, Any]], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Get token count for messages in harmony format"""
        transform_result = self.transform_to_harmony(messages, config)
        
        if transform_result["success"]:
            return {
                "success": True,
                "result": {
                    "token_count": transform_result["result"]["token_count"]
                }
            }
        else:
            return transform_result

    def validate_harmony(self, data: Any, config: Optional[Dict] = None) -> Dict[str, Any]:
        """Validate harmony format structure"""
        try:
            # Basic validation - check if we can create harmony objects
            if isinstance(data, list):
                # Validate as message list
                for msg in data:
                    if not isinstance(msg, dict) or "role" not in msg:
                        return {
                            "success": False,
                            "error": "Invalid message format: missing role"
                        }
                    
                    role_str = msg["role"]
                    try:
                        self._create_role_from_string(role_str)
                    except ValueError as e:
                        return {
                            "success": False,
                            "error": str(e)
                        }
                
                return {
                    "success": True,
                    "result": {
                        "valid": True,
                        "message_count": len(data)
                    }
                }
            else:
                return {
                    "success": False,
                    "error": "Data must be a list of messages"
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"Validation error: {str(e)}",
                "traceback": traceback.format_exc()
            }

    def get_status(self) -> Dict[str, Any]:
        """Get bridge status and capabilities"""
        return {
            "success": True,
            "result": {
                "harmony_available": HARMONY_AVAILABLE,
                "encoding_ready": self.encoding is not None,
                "supported_commands": [
                    "transform_to_harmony",
                    "transform_from_harmony", 
                    "get_token_count",
                    "validate_harmony",
                    "get_status"
                ],
                "supported_roles": ["user", "assistant", "system", "developer", "tool"],
                "version_info": {
                    "python_version": sys.version,
                    "harmony_available": HARMONY_AVAILABLE
                }
            }
        }

def main():
    """Main entry point for the bridge script"""
    bridge = HarmonyBridge()
    
    # Check if we have command line arguments
    if len(sys.argv) > 1:
        # Handle command line mode
        command = sys.argv[1]
        
        if command == "status":
            result = bridge.get_status()
            print(json.dumps(result))
            return
        else:
            print(json.dumps({
                "success": False,
                "error": f"Unknown command line command: {command}"
            }))
            sys.exit(1)
    
    # Handle stdin mode (for TypeScript bridge)
    try:
        # Read input from stdin
        input_line = sys.stdin.read().strip()
        if not input_line:
            print(json.dumps({
                "success": False,
                "error": "No input provided"
            }))
            sys.exit(1)
        
        # Parse JSON input
        try:
            request = json.loads(input_line)
        except json.JSONDecodeError as e:
            print(json.dumps({
                "success": False,
                "error": f"Invalid JSON input: {str(e)}"
            }))
            sys.exit(1)
        
        # Extract command and data
        command = request.get("command")
        data = request.get("data")
        config = request.get("config")
        
        if not command:
            print(json.dumps({
                "success": False,
                "error": "No command specified"
            }))
            sys.exit(1)
        
        # Execute command
        if command == "transform_to_harmony":
            messages = data.get("messages", []) if data else []
            result = bridge.transform_to_harmony(messages, config)
        elif command == "transform_from_harmony":
            messages = data.get("messages", []) if data else []
            result = bridge.transform_from_harmony(messages, config)
        elif command == "get_token_count":
            messages = data.get("messages", []) if data else []
            result = bridge.get_token_count(messages, config)
        elif command == "validate_harmony":
            messages = data.get("messages", []) if data else []
            result = bridge.validate_harmony(messages, config)
        elif command == "get_status":
            result = bridge.get_status()
        else:
            result = {
                "success": False,
                "error": f"Unknown command: {command}"
            }
        
        # Output result as JSON
        print(json.dumps(result))
        
    except Exception as e:
        # Handle any unexpected errors
        error_result = {
            "success": False,
            "error": f"Bridge error: {str(e)}",
            "traceback": traceback.format_exc()
        }
        print(json.dumps(error_result))
        sys.exit(1)

if __name__ == "__main__":
    main()
