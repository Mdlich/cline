"use strict"
Object.defineProperty(exports, "__esModule", { value: true })
exports.harmonyBridge = exports.HarmonyBridge = exports.HarmonyError = void 0
const child_process_1 = require("child_process")
const path_1 = require("path")
const Logger_1 = require("../../../services/logging/Logger")
class HarmonyError extends Error {
	constructor(message, traceback) {
		super(message)
		this.name = "HarmonyError"
		this.traceback = traceback
	}
}
exports.HarmonyError = HarmonyError
class HarmonyBridge {
	constructor(options = {}) {
		// Default to the Python executable from the virtual environment
		this.pythonExecutable = options.pythonExecutable || this.detectPythonExecutable()
		this.bridgeScriptPath = path_1.default.join(__dirname, "harmony_bridge.py")
		this.timeout = options.timeout || 30000 // 30 seconds default timeout
	}
	detectPythonExecutable() {
		// Try to detect the Python executable
		// Priority: venv -> system python3 -> system python
		const possiblePaths = [
			path_1.default.join(process.cwd(), ".venv", "Scripts", "python.exe"), // Windows venv
			path_1.default.join(process.cwd(), ".venv", "bin", "python"), // Unix venv
			"python3",
			"python",
		]
		// For now, return the first one (will be validated at runtime)
		return possiblePaths[0]
	}
	async executePythonCommand(request) {
		return new Promise((resolve, reject) => {
			const child = (0, child_process_1.spawn)(this.pythonExecutable, [this.bridgeScriptPath], {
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
						const response = JSON.parse(stdout)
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
	async transformToHarmony(messages, config) {
		Logger_1.Logger.log(`HarmonyBridge: Transforming ${messages.length} messages to harmony format`)
		const request = {
			command: "transform_to_harmony",
			data: messages,
			config,
		}
		try {
			const response = await this.executePythonCommand(request)
			if (response.success) {
				Logger_1.Logger.log(
					`HarmonyBridge: Successfully transformed to harmony format (${response.result.token_count} tokens)`,
				)
				return response.result
			} else {
				Logger_1.Logger.log(`HarmonyBridge: Failed to transform to harmony format: ${response.error}`)
				throw new HarmonyError(response.error || "Unknown error", response.traceback)
			}
		} catch (error) {
			Logger_1.Logger.log(`HarmonyBridge: Error during harmony transformation: ${error}`)
			throw error
		}
	}
	/**
	 * Parse harmony format tokens back to standard messages
	 */
	async transformFromHarmony(tokens, config) {
		Logger_1.Logger.log(`HarmonyBridge: Parsing ${tokens.length} harmony format tokens`)
		const request = {
			command: "transform_from_harmony",
			data: tokens,
			config,
		}
		try {
			const response = await this.executePythonCommand(request)
			if (response.success) {
				Logger_1.Logger.log(
					`HarmonyBridge: Successfully parsed harmony format (${response.result.message_count} messages)`,
				)
				return response.result
			} else {
				Logger_1.Logger.log(`HarmonyBridge: Failed to parse harmony format: ${response.error}`)
				throw new HarmonyError(response.error || "Unknown error", response.traceback)
			}
		} catch (error) {
			Logger_1.Logger.log(`HarmonyBridge: Error during harmony parsing: ${error}`)
			throw error
		}
	}
	/**
	 * Get token count for messages in harmony format
	 */
	async getTokenCount(messages, config) {
		Logger_1.Logger.log(`HarmonyBridge: Getting token count for ${messages.length} messages in harmony format`)
		const request = {
			command: "get_token_count",
			data: messages,
			config,
		}
		try {
			const response = await this.executePythonCommand(request)
			if (response.success) {
				Logger_1.Logger.log(`HarmonyBridge: Got token count: ${response.result.token_count}`)
				return response.result
			} else {
				Logger_1.Logger.log(`HarmonyBridge: Failed to get token count: ${response.error}`)
				throw new HarmonyError(response.error || "Unknown error", response.traceback)
			}
		} catch (error) {
			Logger_1.Logger.log(`HarmonyBridge: Error getting token count: ${error}`)
			throw error
		}
	}
	/**
	 * Validate harmony format structure
	 */
	async validateHarmony(messages, config) {
		Logger_1.Logger.log(`HarmonyBridge: Validating ${messages.length} messages for harmony format`)
		const request = {
			command: "validate_harmony",
			data: messages,
			config,
		}
		try {
			const response = await this.executePythonCommand(request)
			if (response.success) {
				Logger_1.Logger.log(`HarmonyBridge: Validation complete, valid: ${response.result.valid}`)
				return response.result
			} else {
				Logger_1.Logger.log(`HarmonyBridge: Validation failed: ${response.error}`)
				throw new HarmonyError(response.error || "Unknown error", response.traceback)
			}
		} catch (error) {
			Logger_1.Logger.log(`HarmonyBridge: Error during validation: ${error}`)
			throw error
		}
	}
	/**
	 * Get bridge status and capabilities
	 */
	async getStatus() {
		Logger_1.Logger.log("HarmonyBridge: Getting status")
		const request = {
			command: "get_status",
		}
		try {
			const response = await this.executePythonCommand(request)
			if (response.success) {
				Logger_1.Logger.log(
					`HarmonyBridge: Status retrieved - Harmony available: ${response.result.harmony_available}, Encoding ready: ${response.result.encoding_ready}`,
				)
				return response.result
			} else {
				Logger_1.Logger.log(`HarmonyBridge: Failed to get status: ${response.error}`)
				throw new HarmonyError(response.error || "Unknown error", response.traceback)
			}
		} catch (error) {
			Logger_1.Logger.log(`HarmonyBridge: Error getting status: ${error}`)
			throw error
		}
	}
	/**
	 * Test if the harmony bridge is working
	 */
	async testConnection() {
		try {
			const status = await this.getStatus()
			return status.harmony_available && status.encoding_ready
		} catch (error) {
			Logger_1.Logger.log(`HarmonyBridge: Connection test failed: ${error}`)
			return false
		}
	}
}
exports.HarmonyBridge = HarmonyBridge
// Export a singleton instance for easy use
exports.harmonyBridge = new HarmonyBridge()
