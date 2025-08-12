// Test the corrected GBNF grammar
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

	return grammar
}

console.log("Corrected GBNF Grammar:")
console.log("=======================")
console.log(generateToolNameGrammar())
console.log("=======================")
