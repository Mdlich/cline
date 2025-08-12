// Quick test to see what the GBNF grammar looks like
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
	const toolNameOptions = toolUseNames.map((name) => `"${name}"`).join(" | ")

	return `root       ::= tool_name tail
tool_name  ::= ${toolNameOptions}
tail       ::= [\\u0009\\u000A\\u000D\\u0020-\\uFFFF]*   # let the rest flow (e.g. <|message|>{...})`
}

console.log("Generated GBNF Grammar:")
console.log("=======================")
console.log(generateToolNameGrammar())
console.log("=======================")
console.log("\nThis grammar will:")
console.log("1. Trigger after 'to=' in harmony format")
console.log("2. Constrain the next token to be exactly one of the tool names")
console.log("3. Allow free-form text after the tool name (like ' json<|message|>{...}')")
console.log("4. Prevent the model from adding 'json' to tool names")
