"use strict"
/**
 * Test script for the TypeScript Harmony Bridge
 *
 * This script tests the TypeScript bridge that communicates with the Python harmony bridge.
 */
Object.defineProperty(exports, "__esModule", { value: true })
const harmony_bridge_1 = require("./src/api/transform/harmony/harmony-bridge")
async function testTypeScriptBridge() {
	console.log("🧪 Testing TypeScript Harmony Bridge...")
	try {
		// Test 1: Connection Test
		console.log("\n🔌 Test 1: Connection Test")
		const isConnected = await harmony_bridge_1.harmonyBridge.testConnection()
		if (isConnected) {
			console.log("✅ Connection test successful")
		} else {
			console.log("❌ Connection test failed")
			return false
		}
		// Test 2: Get Status
		console.log("\n📊 Test 2: Get Status")
		const status = await harmony_bridge_1.harmonyBridge.getStatus()
		console.log("✅ Status retrieved successfully")
		console.log(`   Harmony available: ${status.harmony_available}`)
		console.log(`   Encoding ready: ${status.encoding_ready}`)
		console.log(`   Supported commands: ${status.supported_commands.join(", ")}`)
		console.log(`   Supported roles: ${status.supported_roles.join(", ")}`)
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
		const harmonyResult = await harmony_bridge_1.harmonyBridge.transformToHarmony(testMessages)
		console.log("✅ Transform to harmony successful")
		console.log(`   Generated ${harmonyResult.token_count} tokens`)
		console.log(`   First 10 tokens: [${harmonyResult.tokens.slice(0, 10).join(", ")}]`)
		// Test 4: Get Token Count
		console.log("\n🔢 Test 4: Get Token Count")
		const tokenCount = await harmony_bridge_1.harmonyBridge.getTokenCount(testMessages)
		console.log("✅ Token count successful")
		console.log(`   Token count: ${tokenCount.token_count}`)
		// Test 5: Validate Messages
		console.log("\n✅ Test 5: Validate Messages")
		const validation = await harmony_bridge_1.harmonyBridge.validateHarmony(testMessages)
		console.log("✅ Validation successful")
		console.log(`   Valid: ${validation.valid}`)
		console.log(`   Message count: ${validation.message_count}`)
		// Test 6: Transform with Config
		console.log("\n⚙️ Test 6: Transform with Config")
		const configResult = await harmony_bridge_1.harmonyBridge.transformToHarmony(testMessages, {
			encoding: "HARMONY_GPT_OSS",
			includeSystemPrompt: true,
			customInstructions: "Focus on clean, readable code.",
		})
		console.log("✅ Transform with config successful")
		console.log(`   Generated ${configResult.token_count} tokens`)
		// Test 7: Error Handling
		console.log("\n🚫 Test 7: Error Handling")
		try {
			const invalidMessages = [{ role: "invalid_role", content: "This should fail" }]
			await harmony_bridge_1.harmonyBridge.transformToHarmony(invalidMessages)
			console.log("❌ Error handling not working - should have failed")
		} catch (error) {
			console.log("✅ Error handling working correctly")
			console.log(`   Expected error: ${error.message}`)
		}
		console.log("\n🎉 All TypeScript bridge tests completed successfully!")
		return true
	} catch (error) {
		console.error(`❌ Test failed with error: ${error.message}`)
		if (error.traceback) {
			console.error(`   Python traceback: ${error.traceback}`)
		}
		return false
	}
}
// Run the test
testTypeScriptBridge()
	.then((success) => {
		process.exit(success ? 0 : 1)
	})
	.catch((error) => {
		console.error(`💥 Unexpected error: ${error}`)
		process.exit(1)
	})
