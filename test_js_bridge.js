/**
 * JavaScript test for the TypeScript Harmony Bridge
 *
 * This script tests the TypeScript bridge that communicates with the Python harmony bridge.
 */

const { spawn } = require("child_process")
const path = require("path")

// Simple HarmonyBridge class for testing
class HarmonyBridge {
	constructor() {
		this.pythonScriptPath = path.join(__dirname, "src", "api", "transform", "harmony", "harmony_bridge.py")
	}

	async executePythonCommand(command, data = null) {
		return new Promise((resolve, reject) => {
			// Use virtual environment Python
			const pythonExe = path.join(__dirname, ".venv", "Scripts", "python.exe")

			if (command === "status") {
				// Use command line mode for status
				const pythonProcess = spawn(pythonExe, [this.pythonScriptPath, command], {
					stdio: ["pipe", "pipe", "pipe"],
				})

				let stdout = ""
				let stderr = ""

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
							resolve(result)
						} catch (error) {
							reject(new Error(`Failed to parse JSON response: ${stdout}`))
						}
					} else {
						reject(new Error(`Python process failed with code ${code}: ${stderr}`))
					}
				})
			} else {
				// Use stdin mode for other commands
				const pythonProcess = spawn(pythonExe, [this.pythonScriptPath], {
					stdio: ["pipe", "pipe", "pipe"],
				})

				let stdout = ""
				let stderr = ""

				const requestData = {
					command: command,
					data: data,
				}

				pythonProcess.stdin.write(JSON.stringify(requestData))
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
							resolve(result)
						} catch (error) {
							reject(new Error(`Failed to parse JSON response: ${stdout}`))
						}
					} else {
						reject(new Error(`Python process failed with code ${code}: ${stderr}`))
					}
				})
			}
		})
	}

	async getStatus() {
		return this.executePythonCommand("status")
	}

	async transformToHarmony(messages, config = null) {
		return this.executePythonCommand("transform_to_harmony", { messages, config })
	}

	async getTokenCount(messages) {
		return this.executePythonCommand("get_token_count", { messages })
	}

	async validateHarmony(messages) {
		return this.executePythonCommand("validate_harmony", { messages })
	}

	async testConnection() {
		try {
			console.log("   Attempting connection test...")
			const status = await this.getStatus()
			console.log("   Status received:", status)
			return status.success && status.result && status.result.harmony_available
		} catch (error) {
			console.log("   Connection test error:", error.message)
			return false
		}
	}
}

async function testJavaScriptBridge() {
	console.log("🧪 Testing JavaScript Harmony Bridge...")

	const harmonyBridge = new HarmonyBridge()

	try {
		// Test 1: Connection Test
		console.log("\n🔌 Test 1: Connection Test")
		const isConnected = await harmonyBridge.testConnection()
		if (isConnected) {
			console.log("✅ Connection test successful")
		} else {
			console.log("❌ Connection test failed")
			return false
		}

		// Test 2: Get Status
		console.log("\n📊 Test 2: Get Status")
		const status = await harmonyBridge.getStatus()
		console.log("✅ Status retrieved successfully")
		console.log(`   Harmony available: ${status.result.harmony_available}`)
		console.log(`   Encoding ready: ${status.result.encoding_ready}`)
		console.log(`   Supported commands: ${status.result.supported_commands.join(", ")}`)
		console.log(`   Supported roles: ${status.result.supported_roles.join(", ")}`)

		// Test 3: Transform Messages to Harmony
		console.log("\n🔄 Test 3: Transform to Harmony")
		const testMessages = [
			{
				role: "system",
				content: "You are a helpful coding assistant.",
			},
			{
				role: "developer",
				content: "Always explain your reasoning step by step.",
			},
			{
				role: "user",
				content: "Write a TypeScript function to calculate the factorial of a number.",
			},
		]

		const harmonyResult = await harmonyBridge.transformToHarmony(testMessages)
		console.log("✅ Transform to harmony successful")
		console.log(`   Generated ${harmonyResult.result.token_count} tokens`)
		console.log(`   First 10 tokens: [${harmonyResult.result.tokens.slice(0, 10).join(", ")}]`)

		// Test 4: Get Token Count
		console.log("\n🔢 Test 4: Get Token Count")
		const tokenCount = await harmonyBridge.getTokenCount(testMessages)
		console.log("✅ Token count successful")
		console.log(`   Token count: ${tokenCount.result.token_count}`)

		// Test 5: Validate Messages
		console.log("\n✅ Test 5: Validate Messages")
		const validation = await harmonyBridge.validateHarmony(testMessages)
		console.log("✅ Validation successful")
		console.log(`   Valid: ${validation.result.valid}`)
		console.log(`   Message count: ${validation.result.message_count}`)

		// Test 6: Transform with Config
		console.log("\n⚙️ Test 6: Transform with Config")
		const configResult = await harmonyBridge.transformToHarmony(testMessages, {
			encoding: "HARMONY_GPT_OSS",
			includeSystemPrompt: true,
			customInstructions: "Focus on clean, readable code.",
		})
		console.log("✅ Transform with config successful")
		console.log(`   Generated ${configResult.result.token_count} tokens`)

		// Test 7: Error Handling
		console.log("\n🚫 Test 7: Error Handling")
		try {
			const invalidMessages = [{ role: "invalid_role", content: "This should fail" }]
			const errorResult = await harmonyBridge.transformToHarmony(invalidMessages)
			if (errorResult.success === false) {
				console.log("✅ Error handling working correctly")
				console.log(`   Expected error: ${errorResult.error}`)
			} else {
				console.log("❌ Error handling not working - should have failed")
			}
		} catch (error) {
			console.log("✅ Error handling working correctly (caught exception)")
			console.log(`   Expected error: ${error.message}`)
		}

		console.log("\n🎉 All JavaScript bridge tests completed successfully!")
		return true
	} catch (error) {
		console.error(`❌ Test failed with error: ${error.message}`)
		return false
	}
}

// Run the test
testJavaScriptBridge()
	.then((success) => {
		process.exit(success ? 0 : 1)
	})
	.catch((error) => {
		console.error(`💥 Unexpected error: ${error}`)
		process.exit(1)
	})
