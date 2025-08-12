import { spawn, ChildProcess } from "child_process"
import path from "path"
import { Logger } from "../../../services/logging/Logger"

export interface HarmonyMessage {
	role: "user" | "assistant" | "system" | "developer" | "tool"
	content: string | any
}

export interface HarmonyConfig {
	encoding?: "HARMONY_GPT_OSS"
	includeSystemPrompt?: boolean
	customInstructions?: string
}

export interface HarmonyTransformResult {
	tokens: number[]
	token_count: number
	harmony_format: true
}

export interface HarmonyParseResult {
	messages: HarmonyMessage[]
	message_count: number
}

export interface HarmonyTokenCountResult {
	token_count: number
}

export interface HarmonyValidationResult {
	valid: boolean
	message_count?: number
}

export interface HarmonyStatusResult {
	harmony_available: boolean
	encoding_ready: boolean
	supported_commands: string[]
	supported_roles: string[]
	version_info: {
		python_version: string
		harmony_available: boolean
	}
}

export interface HarmonyParseResult {
	type: "tool_call" | "assistant_response" | "unknown"
	tool_name?: string
	parameters?: any
	content?: string
	raw_content: string
}

export interface HarmonyToolCallResult {
	has_tool_call: boolean
	tool_name?: string
	xml_format?: string
	parameters?: any
	content?: string
	type?: string
}

interface HarmonyBridgeRequest {
	command:
		| "transform_to_harmony"
		| "transform_from_harmony"
		| "get_token_count"
		| "validate_harmony"
		| "get_status"
		| "parse_harmony_response"
		| "extract_tool_calls"
	data?: any
	config?: HarmonyConfig
}

interface HarmonyBridgeResponse {
	success: boolean
	result?: any
	error?: string
	traceback?: string
}

export class HarmonyError extends Error {
	public traceback?: string

	constructor(message: string, traceback?: string) {
		super(message)
		this.name = "HarmonyError"
		this.traceback = traceback
	}
}

export class HarmonyBridge {
	private pythonExecutable: string
	private bridgeScriptPath: string
	private timeout: number

	constructor(
		options: {
			pythonExecutable?: string
			timeout?: number
		} = {},
	) {
		// Default to the Python executable from the virtual environment
		this.pythonExecutable = options.pythonExecutable || this.detectPythonExecutable()

		// Path resolution strategy:
		// 1. In development: __dirname = dist/api/transform/harmony, look in src/
		// 2. In production: __dirname = dist/api/transform/harmony, Python file copied to dist/
		let scriptPath: string | undefined

		// Debug: log the current __dirname
		console.log(`__dirname: ${__dirname}`)

		// Try multiple possible locations
		const possiblePaths = [
			// Same directory as compiled JS (production build)
			path.join(__dirname, "harmony_bridge.py"),
			// If __dirname is the dist root (common in Extension Development Host)
			path.join(__dirname, "api", "transform", "harmony", "harmony_bridge.py"),
			// Relative to project root (development fallback)
			path.resolve(__dirname, "..", "..", "..", "..", "src", "api", "transform", "harmony", "harmony_bridge.py"),
			// If we're in the wrong dist subdirectory
			path.resolve(__dirname, "..", "..", "harmony_bridge.py"),
		]

		console.log(`Checking possible Python script paths:`)
		for (const testPath of possiblePaths) {
			const exists = require("fs").existsSync(testPath)
			console.log(`  ${testPath} - ${exists ? "EXISTS" : "NOT FOUND"}`)
			if (exists && !scriptPath) {
				scriptPath = testPath
			}
		}

		// Fallback if none found
		if (!scriptPath) {
			scriptPath = possiblePaths[0]
			console.warn(`No Python script found, using fallback: ${scriptPath}`)
		}

		this.bridgeScriptPath = scriptPath
		this.timeout = options.timeout || 30000 // 30 seconds default timeout

		// Use console.log during initialization to avoid HostProvider dependency
		console.log(`HarmonyBridge initialized with Python: ${this.pythonExecutable}`)
		console.log(`HarmonyBridge script path: ${this.bridgeScriptPath}`)
		console.log(`Script exists: ${require("fs").existsSync(this.bridgeScriptPath)}`)
	}

	private detectPythonExecutable(): string {
		// Try to detect the Python executable
		// Priority: explicit system paths -> venv -> system python3 -> system python

		// Get the extension root directory (where package.json is located)
		// The bridge script is in src/api/transform/harmony, so we go up to the root
		const extensionRoot = path.resolve(__dirname, "..", "..", "..", "..")

		const possiblePaths = [
			"C:\\Python313\\python.exe", // Common Windows Python installation
			"C:\\Python312\\python.exe", // Python 3.12
			"C:\\Python311\\python.exe", // Python 3.11
			path.join(extensionRoot, ".venv", "Scripts", "python.exe"), // Windows venv
			path.join(extensionRoot, ".venv", "bin", "python"), // Unix venv
			"python3",
			"python",
		]

		// For now, return the first one (will be validated at runtime)
		console.log(`Trying Python executable paths:`, possiblePaths.slice(0, 3))
		console.log(`Using Python executable: ${possiblePaths[0]}`)
		return possiblePaths[0]
	}

	private async executePythonCommand(request: HarmonyBridgeRequest): Promise<HarmonyBridgeResponse> {
		return new Promise((resolve, reject) => {
			const child: ChildProcess = spawn(this.pythonExecutable, [this.bridgeScriptPath], {
				stdio: ["pipe", "pipe", "pipe"],
				timeout: this.timeout,
			})

			let stdout = ""
			let stderr = ""

			// Set up data handlers
			child.stdout?.on("data", (data) => {
				stdout += data.toString()
			})

			child.stderr?.on("data", (data) => {
				stderr += data.toString()
			})

			// Set up completion handler
			child.on("close", (code) => {
				if (code === 0) {
					try {
						const response: HarmonyBridgeResponse = JSON.parse(stdout)
						resolve(response)
					} catch (parseError) {
						reject(new HarmonyError(`Failed to parse Python bridge response: ${parseError}. Output: ${stdout}`))
					}
				} else {
					reject(new HarmonyError(`Python bridge exited with code ${code}. Stderr: ${stderr}. Stdout: ${stdout}`))
				}
			})

			// Set up error handler
			child.on("error", (error) => {
				reject(new HarmonyError(`Failed to execute Python bridge: ${error.message}`))
			})

			// Send request to Python process
			try {
				const requestJson = JSON.stringify(request)
				child.stdin?.write(requestJson)
				child.stdin?.end()
			} catch (writeError) {
				reject(new HarmonyError(`Failed to send data to Python bridge: ${writeError}`))
			}
		})
	}

	/**
	 * Transform standard messages to harmony format tokens
	 */
	async transformToHarmony(messages: HarmonyMessage[], config?: HarmonyConfig): Promise<HarmonyTransformResult> {
		Logger.log(`HarmonyBridge: Transforming ${messages.length} messages to harmony format`)

		const request: HarmonyBridgeRequest = {
			command: "transform_to_harmony",
			data: messages,
			config,
		}

		try {
			const response = await this.executePythonCommand(request)

			if (response.success) {
				Logger.log(`HarmonyBridge: Successfully transformed to harmony format (${response.result.token_count} tokens)`)
				return response.result as HarmonyTransformResult
			} else {
				Logger.log(`HarmonyBridge: Failed to transform to harmony format: ${response.error}`)
				throw new HarmonyError(response.error || "Unknown error", response.traceback)
			}
		} catch (error) {
			Logger.log(`HarmonyBridge: Error during harmony transformation: ${error}`)
			throw error
		}
	}

	/**
	 * Parse harmony format tokens back to standard messages
	 */
	async transformFromHarmony(tokens: number[], config?: HarmonyConfig): Promise<HarmonyParseResult> {
		Logger.log(`HarmonyBridge: Parsing ${tokens.length} harmony format tokens`)

		const request: HarmonyBridgeRequest = {
			command: "transform_from_harmony",
			data: tokens,
			config,
		}

		try {
			const response = await this.executePythonCommand(request)

			if (response.success) {
				Logger.log(`HarmonyBridge: Successfully parsed harmony format (${response.result.message_count} messages)`)
				return response.result as HarmonyParseResult
			} else {
				Logger.log(`HarmonyBridge: Failed to parse harmony format: ${response.error}`)
				throw new HarmonyError(response.error || "Unknown error", response.traceback)
			}
		} catch (error) {
			Logger.log(`HarmonyBridge: Error during harmony parsing: ${error}`)
			throw error
		}
	}

	/**
	 * Get token count for messages in harmony format
	 */
	async getTokenCount(messages: HarmonyMessage[], config?: HarmonyConfig): Promise<HarmonyTokenCountResult> {
		Logger.log(`HarmonyBridge: Getting token count for ${messages.length} messages in harmony format`)

		const request: HarmonyBridgeRequest = {
			command: "get_token_count",
			data: messages,
			config,
		}

		try {
			const response = await this.executePythonCommand(request)

			if (response.success) {
				Logger.log(`HarmonyBridge: Got token count: ${response.result.token_count}`)
				return response.result as HarmonyTokenCountResult
			} else {
				Logger.log(`HarmonyBridge: Failed to get token count: ${response.error}`)
				throw new HarmonyError(response.error || "Unknown error", response.traceback)
			}
		} catch (error) {
			Logger.log(`HarmonyBridge: Error getting token count: ${error}`)
			throw error
		}
	}

	/**
	 * Validate harmony format structure
	 */
	async validateHarmony(messages: HarmonyMessage[], config?: HarmonyConfig): Promise<HarmonyValidationResult> {
		Logger.log(`HarmonyBridge: Validating ${messages.length} messages for harmony format`)

		const request: HarmonyBridgeRequest = {
			command: "validate_harmony",
			data: messages,
			config,
		}

		try {
			const response = await this.executePythonCommand(request)

			if (response.success) {
				Logger.log(`HarmonyBridge: Validation complete, valid: ${response.result.valid}`)
				return response.result as HarmonyValidationResult
			} else {
				Logger.log(`HarmonyBridge: Validation failed: ${response.error}`)
				throw new HarmonyError(response.error || "Unknown error", response.traceback)
			}
		} catch (error) {
			Logger.log(`HarmonyBridge: Error during validation: ${error}`)
			throw error
		}
	}

	/**
	 * Get bridge status and capabilities
	 */
	async getStatus(): Promise<HarmonyStatusResult> {
		Logger.log("HarmonyBridge: Getting status")

		const request: HarmonyBridgeRequest = {
			command: "get_status",
		}

		try {
			const response = await this.executePythonCommand(request)

			if (response.success) {
				Logger.log(
					`HarmonyBridge: Status retrieved - Harmony available: ${response.result.harmony_available}, Encoding ready: ${response.result.encoding_ready}`,
				)
				return response.result as HarmonyStatusResult
			} else {
				Logger.log(`HarmonyBridge: Failed to get status: ${response.error}`)
				throw new HarmonyError(response.error || "Unknown error", response.traceback)
			}
		} catch (error) {
			Logger.log(`HarmonyBridge: Error getting status: ${error}`)
			throw error
		}
	}

	/**
	 * Test if the harmony bridge is working
	 */
	async testConnection(): Promise<boolean> {
		try {
			const status = await this.getStatus()
			return status.harmony_available && status.encoding_ready
		} catch (error) {
			Logger.log(`HarmonyBridge: Connection test failed: ${error}`)
			return false
		}
	}

	/**
	 * Parse harmony format response text
	 */
	async parseHarmonyResponse(responseText: string, config?: HarmonyConfig): Promise<HarmonyParseResult> {
		const request: HarmonyBridgeRequest = {
			command: "parse_harmony_response",
			data: { response: responseText },
			config,
		}

		const response = await this.executePythonCommand(request)
		if (response.success) {
			return response.result as HarmonyParseResult
		} else {
			throw new HarmonyError(response.error || "Unknown error parsing harmony response")
		}
	}

	/**
	 * Extract tool calls from harmony format response and convert to XML
	 */
	async extractToolCalls(responseText: string, config?: HarmonyConfig): Promise<HarmonyToolCallResult> {
		const request: HarmonyBridgeRequest = {
			command: "extract_tool_calls",
			data: { response: responseText },
			config,
		}

		const response = await this.executePythonCommand(request)
		if (response.success) {
			return response.result as HarmonyToolCallResult
		} else {
			throw new HarmonyError(response.error || "Unknown error extracting tool calls")
		}
	}
}

// Export a singleton instance for easy use
// Lazy initialization to avoid HostProvider dependency during module loading
let _harmonyBridgeInstance: HarmonyBridge | null = null

export function getHarmonyBridge(): HarmonyBridge {
	if (!_harmonyBridgeInstance) {
		_harmonyBridgeInstance = new HarmonyBridge()
	}
	return _harmonyBridgeInstance
}

// For backward compatibility, create a proxy that lazy-loads the bridge
export const harmonyBridge = new Proxy({} as HarmonyBridge, {
	get(target, prop) {
		const instance = getHarmonyBridge()
		const value = (instance as any)[prop]
		if (typeof value === "function") {
			return value.bind(instance)
		}
		return value
	},
})
