import { Anthropic } from "@anthropic-ai/sdk"
import OpenAI, { AzureOpenAI } from "openai"
import { withRetry } from "../retry"
import { azureOpenAiDefaultApiVersion, ModelInfo, openAiModelInfoSaneDefaults, OpenAiCompatibleModelInfo } from "@shared/api"
import { ApiHandler } from "../index"
import { convertToOpenAiMessages } from "../transform/openai-format"
import { ApiStream, ApiStreamChunk } from "../transform/stream"
import { convertToR1Format } from "../transform/r1-format"
import type { ChatCompletionReasoningEffort } from "openai/resources/chat/completions"
import { harmonyBridge } from "../transform/harmony/harmony-bridge"
import { Logger } from "../../services/logging/Logger"
import { toolUseNames } from "../../core/assistant-message"

interface OpenAiHandlerOptions {
	openAiApiKey?: string
	openAiBaseUrl?: string
	azureApiVersion?: string
	openAiHeaders?: Record<string, string>
	openAiModelId?: string
	openAiModelInfo?: OpenAiCompatibleModelInfo
	reasoningEffort?: string
	useHarmonyFormat?: boolean
}

export class OpenAiHandler implements ApiHandler {
	private options: OpenAiHandlerOptions
	private client: OpenAI | undefined

	constructor(options: OpenAiHandlerOptions) {
		this.options = options
	}

	private logConversationToFile(systemPrompt: string, messages: Anthropic.Messages.MessageParam[], response: string): void {
		try {
			const fs = require("fs")
			const path = require("path")
			const os = require("os")

			const logDir = path.join(os.tmpdir(), "cline-harmony-logs")
			if (!fs.existsSync(logDir)) {
				fs.mkdirSync(logDir, { recursive: true })
			}

			const timestamp = new Date().toISOString().replace(/[:.]/g, "-")
			const logFile = path.join(logDir, `harmony-conversation-${timestamp}.json`)

			const logData = {
				timestamp: new Date().toISOString(),
				systemPrompt,
				messages,
				response,
				responseLength: response.length,
				modelInfo: this.options.openAiModelInfo,
				useHarmonyFormat: this.options.useHarmonyFormat,
			}

			fs.writeFileSync(logFile, JSON.stringify(logData, null, 2))

			// Print to both Logger and console for visibility
			const logMessage = `📝 Harmony conversation logged to: ${logFile}`
			Logger.info(logMessage)
			console.log(logMessage)

			// Also print a shorter debug-friendly message
			console.log(`🔍 Debug log: ${path.basename(logFile)} in ${logDir}`)
		} catch (error: any) {
			const errorMessage = `Failed to log conversation: ${error.message}`
			Logger.error(errorMessage)
			console.error(errorMessage)
		}
	}

	private ensureClient(): OpenAI {
		if (!this.client) {
			if (!this.options.openAiApiKey) {
				throw new Error("OpenAI API key is required")
			}
			try {
				// Azure API shape slightly differs from the core API shape: https://github.com/openai/openai-node?tab=readme-ov-file#microsoft-azure-openai
				// Use azureApiVersion to determine if this is an Azure endpoint, since the URL may not always contain 'azure.com'
				if (
					this.options.azureApiVersion ||
					((this.options.openAiBaseUrl?.toLowerCase().includes("azure.com") ||
						this.options.openAiBaseUrl?.toLowerCase().includes("azure.us")) &&
						!this.options.openAiModelId?.toLowerCase().includes("deepseek"))
				) {
					this.client = new AzureOpenAI({
						baseURL: this.options.openAiBaseUrl,
						apiKey: this.options.openAiApiKey,
						apiVersion: this.options.azureApiVersion || azureOpenAiDefaultApiVersion,
						defaultHeaders: this.options.openAiHeaders,
					})
				} else {
					this.client = new OpenAI({
						baseURL: this.options.openAiBaseUrl,
						apiKey: this.options.openAiApiKey,
						defaultHeaders: this.options.openAiHeaders,
					})
				}
			} catch (error: any) {
				throw new Error(`Error creating OpenAI client: ${error.message}`)
			}
		}
		return this.client
	}

	private generateToolNameGrammar(): string {
		// Generate GBNF grammar that only constrains tool names after "to="
		// Split tool names into multiple lines to avoid long line issues
		const toolNames = toolUseNames.map((name) => `"${name}"`)

		// Create multi-line tool_name definition to avoid grammar parsing issues
		let toolNameDefinition = "tool_name  ::= "
		for (let i = 0; i < toolNames.length; i++) {
			if (i === 0) {
				toolNameDefinition += toolNames[i]
			} else if (i % 3 === 0) {
				// Start new line every 3 tools for readability
				toolNameDefinition += "\n             | " + toolNames[i]
			} else {
				toolNameDefinition += " | " + toolNames[i]
			}
		}

		const grammar = `root ::= tool_name tail
${toolNameDefinition}
tail ::= [^\\n]*`

		Logger.info(`Generated GBNF grammar for tool names:\n${grammar}`)
		return grammar
	}

	private transformSystemPromptForHarmony(systemPrompt: string): string {
		Logger.info("Transforming system prompt for harmony format...")
		Logger.info(`Original system prompt length: ${systemPrompt.length}`)

		// Replace the XML tool formatting section with harmony format instructions
		const harmonyToolInstructions = `# Tool Use Formatting

Tool use is formatted using the harmony format. When you need to use a tool, respond with the following EXACT structure:

<|start|>assistant<|channel|>commentary to=functions.TOOL_NAME <|constrain|>json<|message|>{"parameter1": "value1", "parameter2": "value2"}<|call|>

*** ABSOLUTELY CRITICAL FORMAT REQUIREMENTS ***
1. Tool calls MUST use: to=functions.TOOL_NAME (with "functions." prefix - THIS IS MANDATORY)
2. MUST include the EXACT sequence: <|constrain|>json<|message|> (the <|constrain|> token is REQUIRED - DO NOT OMIT!)
3. MUST end with: <|call|> (NOT <|end|>)
4. Tool calls MUST go to the commentary channel

*** WRONG FORMAT (DO NOT USE) ***:
to=functions.ask_followup_question json<|message|>
❌ Missing <|constrain|> token - this will BREAK the system!

*** CORRECT FORMAT (ALWAYS USE) ***:
to=functions.ask_followup_question <|constrain|>json<|message|>
✅ Includes required <|constrain|> token

EXACT format template (COPY EXACTLY):
<|start|>assistant<|channel|>commentary to=functions.TOOL_NAME <|constrain|>json<|message|>{JSON_PARAMETERS}<|call|>

The TOOL_NAME must be EXACTLY one of these names:
- execute_command
- read_file
- write_to_file
- replace_in_file
- search_files
- list_files
- list_code_definition_names
- browser_action
- use_mcp_tool
- access_mcp_resource
- ask_followup_question
- plan_mode_respond
- load_mcp_documentation
- attempt_completion
- new_task
- condense
- report_bug
- new_rule
- web_fetch

Examples with EXACT correct harmony format (NOTE THE <|constrain|> TOKEN IN EACH):

<|start|>assistant<|channel|>commentary to=functions.read_file <|constrain|>json<|message|>{"path": "src/main.js"}<|call|>

<|start|>assistant<|channel|>commentary to=functions.write_to_file <|constrain|>json<|message|>{"path": "index.html", "content": "<html></html>"}<|call|>

<|start|>assistant<|channel|>commentary to=functions.ask_followup_question <|constrain|>json<|message|>{"question": "What programming language would you prefer?", "options": ["JavaScript", "Python", "TypeScript"]}<|call|>

<|start|>assistant<|channel|>commentary to=functions.execute_command <|constrain|>json<|message|>{"command": "npm install", "requires_approval": false}<|call|>

REMEMBER: ALWAYS include the <|constrain|> token between the function name and json! Without it, tool calls will fail completely!`

		// Try multiple regex patterns to catch different XML formatting variations
		const xmlPatterns = [
			/# Tool Use Formatting[\s\S]*?Always adhere to this format for the tool use to ensure proper parsing and execution\./,
			/## Tool Use[\s\S]*?Always use this exact format for tool calls\./,
			/# XML Tool Use[\s\S]*?<\/\w+>/,
			/When you need to use a tool[\s\S]*?<\/\w+>/,
			/<tool_use>[\s\S]*?<\/tool_use>/,
		]

		let transformedPrompt = systemPrompt
		let matched = false

		for (const pattern of xmlPatterns) {
			if (pattern.test(systemPrompt)) {
				transformedPrompt = systemPrompt.replace(pattern, harmonyToolInstructions)
				matched = true
				Logger.info(`Transformed system prompt using pattern: ${pattern}`)
				break
			}
		}

		if (!matched) {
			Logger.warn("No XML tool formatting section found to replace - appending harmony instructions")
			transformedPrompt = systemPrompt + "\n\n" + harmonyToolInstructions
		}

		Logger.info(`Transformed system prompt length: ${transformedPrompt.length}`)
		return transformedPrompt
	}

	@withRetry()
	async *createMessage(systemPrompt: string, messages: Anthropic.Messages.MessageParam[]): ApiStream {
		const client = this.ensureClient()
		const modelId = this.options.openAiModelId ?? ""
		const isDeepseekReasoner = modelId.includes("deepseek-reasoner")
		const isR1FormatRequired = this.options.openAiModelInfo?.isR1FormatRequired ?? false
		const isReasoningModelFamily = modelId.includes("o1") || modelId.includes("o3") || modelId.includes("o4")

		// Transform system prompt for harmony format if needed
		let finalSystemPrompt = systemPrompt
		if (this.options.useHarmonyFormat && systemPrompt) {
			finalSystemPrompt = this.transformSystemPromptForHarmony(systemPrompt)
		}

		let openAiMessages: OpenAI.Chat.ChatCompletionMessageParam[] = [
			{ role: "system", content: finalSystemPrompt },
			...convertToOpenAiMessages(messages),
		]
		let temperature: number | undefined = this.options.openAiModelInfo?.temperature ?? openAiModelInfoSaneDefaults.temperature
		let reasoningEffort: ChatCompletionReasoningEffort | undefined = undefined
		let maxTokens: number | undefined

		if (this.options.openAiModelInfo?.maxTokens && this.options.openAiModelInfo.maxTokens > 0) {
			maxTokens = Number(this.options.openAiModelInfo.maxTokens)
		} else {
			maxTokens = undefined
		}

		// RE-ENABLE HARMONY FORMAT INTEGRATION WITH PROPER RESPONSE PARSING
		if (this.options.useHarmonyFormat) {
			try {
				Logger.info("Using Harmony format for llama.cpp + GPT-OSS")
				// Note: We'll handle response conversion in the stream processing
				// For now, let messages pass through normally to the model
			} catch (error: any) {
				Logger.error(`Harmony format setup failed: ${error.message}`)
				Logger.warn("Falling back to standard OpenAI format")
			}
		}

		if (isDeepseekReasoner || isR1FormatRequired) {
			openAiMessages = convertToR1Format([{ role: "user", content: systemPrompt }, ...messages])
		}

		if (isReasoningModelFamily) {
			openAiMessages = [{ role: "developer", content: systemPrompt }, ...convertToOpenAiMessages(messages)]
			temperature = undefined // does not support temperature
			reasoningEffort = (this.options.reasoningEffort as ChatCompletionReasoningEffort) || "medium"
		}

		// Prepare request configuration
		const requestConfig: any = {
			model: modelId,
			messages: openAiMessages,
			temperature,
			max_tokens: maxTokens,
			reasoning_effort: reasoningEffort,
			stream: true,
			stream_options: { include_usage: true },
		}

		// Note: Lazy grammar temporarily disabled due to GBNF parsing issues
		// The system prompt transformation should help reduce tool name confusion
		// if (this.options.useHarmonyFormat) {
		// 	requestConfig.grammar = this.generateToolNameGrammar()
		// 	requestConfig.grammar_lazy = true
		// 	requestConfig.grammar_triggers = [{ "word": "to=", "at_start": false }]
		// 	Logger.info("Added lazy grammar for harmony format tool name constraints")
		// }

		const stream = await client.chat.completions.create(requestConfig)

		// Handle harmony format response conversion if enabled
		if (this.options.useHarmonyFormat) {
			yield* this.processHarmonyStream(stream, systemPrompt, messages)
		} else {
			yield* this.processStandardStream(stream)
		}
	}

	private async *processHarmonyStream(
		stream: any,
		systemPrompt: string,
		messages: Anthropic.Messages.MessageParam[],
	): ApiStream {
		let fullResponse = ""
		let hasUsage = false
		let allTextChunks: string[] = []

		// Collect the full response first WITHOUT yielding text chunks
		for await (const chunk of stream) {
			const delta = chunk.choices[0]?.delta
			if (delta?.content) {
				fullResponse += delta.content
				allTextChunks.push(delta.content)
				// DON'T yield text chunks yet - we need to process for tool calls first
			}

			if (delta && "reasoning_content" in delta && delta.reasoning_content) {
				yield {
					type: "reasoning",
					reasoning: (delta.reasoning_content as string | undefined) || "",
				}
			}

			if (chunk.usage && !hasUsage) {
				hasUsage = true
				yield {
					type: "usage",
					inputTokens: chunk.usage.prompt_tokens || 0,
					outputTokens: chunk.usage.completion_tokens || 0,
					// @ts-ignore-next-line
					cacheReadTokens: chunk.usage.prompt_tokens_details?.cached_tokens || 0,
					// @ts-ignore-next-line
					cacheWriteTokens: chunk.usage.prompt_cache_miss_tokens || 0,
				}
			}
		}

		// Now process the full response for tool calls
		if (fullResponse.trim()) {
			try {
				// Log the full conversation for debugging
				this.logConversationToFile(systemPrompt, messages, fullResponse)

				Logger.info("Processing harmony format response for tool calls")
				Logger.info(`Full response length: ${fullResponse.length} characters`)
				Logger.info(`Full response preview: ${fullResponse.substring(0, 200)}...`)

				const toolCallResult = await harmonyBridge.extractToolCalls(fullResponse)

				Logger.info(`Tool call result: ${JSON.stringify(toolCallResult, null, 2)}`)

				if (toolCallResult.has_tool_call && toolCallResult.xml_format) {
					Logger.info(`Harmony tool call detected: ${toolCallResult.tool_name}`)
					Logger.info(`XML format: ${toolCallResult.xml_format}`)
					// Yield ONLY the XML tool call, not the original harmony format
					yield {
						type: "text",
						text: toolCallResult.xml_format,
					}
				} else {
					Logger.info("No tool call detected in harmony response, yielding original text")
					// No tool call detected, yield the original response
					yield {
						type: "text",
						text: fullResponse,
					}
				}
			} catch (error: any) {
				Logger.error(`Harmony response processing failed: ${error.message}`)
				Logger.error(`Error stack: ${error.stack}`)
				// On error, yield the original response
				yield {
					type: "text",
					text: fullResponse,
				}
			}
		}
	}

	private async *processStandardStream(stream: any): ApiStream {
		for await (const chunk of stream) {
			const delta = chunk.choices[0]?.delta
			if (delta?.content) {
				yield {
					type: "text",
					text: delta.content,
				}
			}

			if (delta && "reasoning_content" in delta && delta.reasoning_content) {
				yield {
					type: "reasoning",
					reasoning: (delta.reasoning_content as string | undefined) || "",
				}
			}

			if (chunk.usage) {
				yield {
					type: "usage",
					inputTokens: chunk.usage.prompt_tokens || 0,
					outputTokens: chunk.usage.completion_tokens || 0,
					// @ts-ignore-next-line
					cacheReadTokens: chunk.usage.prompt_tokens_details?.cached_tokens || 0,
					// @ts-ignore-next-line
					cacheWriteTokens: chunk.usage.prompt_cache_miss_tokens || 0,
				}
			}
		}
	}

	getModel(): { id: string; info: ModelInfo } {
		return {
			id: this.options.openAiModelId ?? "",
			info: this.options.openAiModelInfo ?? openAiModelInfoSaneDefaults,
		}
	}
}
