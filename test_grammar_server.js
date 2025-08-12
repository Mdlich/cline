const https = require("https")
const http = require("http")

// Test configuration
const SERVER_URL = "http://localhost:8080" // Adjust this to your llama.cpp server URL
const MODEL_NAME = "gpt-oss-20b" // Adjust this to your model name

// Tool names from Cline
const toolUseNames = [
	"execute_command",
	"read_file",
	"write_to_file",
	"replace_in_file",
	"search_files",
	"list_files",
	"list_code_definition_names",
	"browser_action",
	"use_mcp_tool",
	"access_mcp_resource",
	"ask_followup_question",
	"plan_mode_respond",
	"load_mcp_documentation",
	"attempt_completion",
	"new_task",
	"condense",
	"report_bug",
	"new_rule",
	"web_fetch",
]

function generateToolNameGrammar() {
	// Proper GBNF grammar using correct syntax for llama.cpp
	const grammar = `root ::= "execute_command" | "read_file" | "write_to_file" | "replace_in_file" | "search_files" | "list_files" | "list_code_definition_names" | "browser_action" | "use_mcp_tool" | "access_mcp_resource" | "ask_followup_question" | "plan_mode_respond" | "load_mcp_documentation" | "attempt_completion" | "new_task" | "condense" | "report_bug" | "new_rule" | "web_fetch"`

	return grammar
}

function testGrammarWithServer() {
	const grammar = generateToolNameGrammar()

	console.log("Testing GBNF Grammar with llama.cpp server:")
	console.log("===========================================")
	console.log(grammar)
	console.log("===========================================\n")

	const requestBody = JSON.stringify({
		model: MODEL_NAME,
		messages: [
			{
				role: "system",
				content:
					'You are a helpful assistant. When you need to use a tool, respond with harmony format: <|start|>assistant<|channel|>commentary to=tool_name json<|message|>{"param": "value"}<|end|>',
			},
			{
				role: "user",
				content: "Please read a file called 'test.txt'",
			},
		],
		// Remove grammar for now to test without constraints
		max_tokens: 100,
		temperature: 0.7,
		stream: false,
	})

	const url = new URL(`${SERVER_URL}/v1/chat/completions`)
	const options = {
		hostname: url.hostname,
		port: url.port || (url.protocol === "https:" ? 443 : 80),
		path: url.pathname,
		method: "POST",
		headers: {
			"Content-Type": "application/json",
			"Content-Length": Buffer.byteLength(requestBody),
		},
	}

	const client = url.protocol === "https:" ? https : http

	const req = client.request(options, (res) => {
		console.log(`Response Status: ${res.statusCode}`)
		console.log(`Response Headers:`, res.headers)

		let responseBody = ""
		res.on("data", (chunk) => {
			responseBody += chunk
		})

		res.on("end", () => {
			console.log("\nResponse Body:")
			try {
				const parsed = JSON.parse(responseBody)
				console.log(JSON.stringify(parsed, null, 2))

				if (parsed.choices && parsed.choices[0] && parsed.choices[0].message) {
					console.log("\nGenerated Content:")
					console.log(parsed.choices[0].message.content)
				}
			} catch (error) {
				console.log("Raw response:", responseBody)
				console.log("Parse error:", error.message)
			}
		})
	})

	req.on("error", (error) => {
		console.error("Request error:", error.message)
		console.log("\nTroubleshooting:")
		console.log("1. Make sure your llama.cpp server is running")
		console.log("2. Check the SERVER_URL is correct")
		console.log("3. Verify the model name is correct")
		console.log("4. Ensure the server supports grammar constraints")
	})

	console.log(`Making request to: ${SERVER_URL}/v1/chat/completions`)
	console.log(`Request body length: ${requestBody.length} bytes\n`)

	req.write(requestBody)
	req.end()
}

// Run the test
testGrammarWithServer()
