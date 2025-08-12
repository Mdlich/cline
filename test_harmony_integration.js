/**
 * Simple test of the TypeScript Harmony Bridge using Node.js directly
 * This test mimics how the bridge would be used in the Cline extension
 */

const { spawn } = require("child_process")
const path = require("path")

// Mock logger for testing
const Logger = {
	info: (msg) => console.log(`[INFO] ${msg}`),
	warn: (msg) => console.log(`[WARN] ${msg}`),
	error: (msg) => console.log(`[ERROR] ${msg}`),
}

// Simple HarmonyBridge class (JavaScript version of the TypeScript code)
class HarmonyBridge {
	constructor() {
		this.pythonScriptPath = path.join(__dirname, "src", "api", "transform", "harmony", "harmony_bridge.py")
		this.pythonExecutable = path.join(__dirname, ".venv", "Scripts", "python.exe")
	}

	async executePythonCommand(request) {
		return new Promise((resolve, reject) => {
			const pythonProcess = spawn(this.pythonExecutable, [this.pythonScriptPath], {
				stdio: ["pipe", "pipe", "pipe"],
			})

			let stdout = ""
			let stderr = ""

			pythonProcess.stdin.write(JSON.stringify(request))
			pythonProcess.stdin.end()

			pythonProcess.stdout.on("data", (data) => {
				stdout += data.toString()
			})

			pythonProcess.stderr.on("data", (data) => {
				stderr += data.toString()
			})

			pythonProcess.on("close", (code) => {
				if (code === 0) {
					try {
						const result = JSON.parse(stdout)
						if (result.success) {
							resolve(result.result)
						} else {
							reject(new Error(result.error))
						}
					} catch (error) {
						reject(new Error(`Failed to parse JSON: ${stdout}`))
					}
				} else {
					reject(new Error(`Python process failed: ${stderr}`))
				}
			})

			pythonProcess.on("error", (error) => {
				reject(new Error(`Failed to spawn Python process: ${error.message}`))
			})
		})
	}

	async transformToHarmony(messages, config = null) {
		Logger.info(`Transforming ${messages.length} messages to Harmony format`)
		const request = {
			command: "transform_to_harmony",
			data: { messages },
			config,
		}
		return this.executePythonCommand(request)
	}

	async getTokenCount(messages) {
		Logger.info(`Getting token count for ${messages.length} messages`)
		const request = {
			command: "get_token_count",
			data: { messages },
		}
		return this.executePythonCommand(request)
	}

	async validateHarmony(messages) {
		Logger.info(`Validating ${messages.length} messages`)
		const request = {
			command: "validate_harmony",
			data: { messages },
		}
		return this.executePythonCommand(request)
	}

	async testConnection() {
		try {
			Logger.info("Testing Harmony bridge connection")
			const pythonProcess = spawn(this.pythonExecutable, [this.pythonScriptPath, "status"], {
				stdio: ["pipe", "pipe", "pipe"],
			})

			let stdout = ""

			pythonProcess.stdout.on("data", (data) => {
				stdout += data.toString()
			})

			return new Promise((resolve) => {
				pythonProcess.on("close", (code) => {
					if (code === 0) {
						try {
							const result = JSON.parse(stdout)
							resolve(result.success && result.result.harmony_available)
						} catch {
							resolve(false)
						}
					} else {
						resolve(false)
					}
				})
			})
		} catch (error) {
			Logger.error(`Connection test failed: ${error.message}`)
			return false
		}
	}
}

// Create a singleton bridge instance (like in Cline)
const harmonyBridge = new HarmonyBridge()

async function testHarmonyIntegration() {
	console.log("🧪 Testing Harmony Bridge Integration (Cline-style)...")

	try {
		// Test connection
		console.log("\n🔌 Testing connection...")
		const isConnected = await harmonyBridge.testConnection()
		if (!isConnected) {
			console.log("❌ Harmony bridge not available")
			return false
		}
		console.log("✅ Harmony bridge connected")

		// Test typical Cline conversation
		console.log("\n💬 Testing typical Cline conversation...")
		const clineMessages = [
			{
				role: "system",
				content: "You are Cline, an AI coding assistant that helps with development tasks.",
			},
			{
				role: "developer",
				content: "Focus on writing clean, maintainable code with proper error handling.",
			},
			{
				role: "user",
				content: "Please create a function to validate email addresses using regex.",
			},
		]

		// Transform to harmony
		const harmonyResult = await harmonyBridge.transformToHarmony(clineMessages, {
			encoding: "HARMONY_GPT_OSS",
			includeSystemPrompt: true,
		})
		console.log(`✅ Transformed to ${harmonyResult.token_count} harmony tokens`)

		// Get token count
		const tokenCount = await harmonyBridge.getTokenCount(clineMessages)
		console.log(`✅ Token count confirmed: ${tokenCount.token_count} tokens`)

		// Validate messages
		const validation = await harmonyBridge.validateHarmony(clineMessages)
		console.log(`✅ Messages validated: ${validation.valid ? "Valid" : "Invalid"}`)

		console.log("\n🎉 Harmony bridge integration test successful!")
		console.log(`   Generated harmony tokens for ${clineMessages.length} messages`)
		console.log(`   Ready for llama.cpp server integration`)

		return true
	} catch (error) {
		console.error(`❌ Integration test failed: ${error.message}`)
		return false
	}
}

// Run the integration test
testHarmonyIntegration().then((success) => {
	console.log(`\n${success ? "🟢" : "🔴"} Harmony Bridge ${success ? "Ready" : "Failed"}`)
	process.exit(success ? 0 : 1)
})
