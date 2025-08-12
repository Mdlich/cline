const path = require("path")
const fs = require("fs")

// Test both scenarios: proper subdirectory and dist root
const scenarios = [
	{ name: "Proper subdirectory", dirname: path.join(__dirname, "dist", "api", "transform", "harmony") },
	{ name: "Dist root (Extension Host)", dirname: path.join(__dirname, "dist") },
]

scenarios.forEach((scenario) => {
	console.log(`\n=== ${scenario.name} ===`)
	console.log("__dirname:", scenario.dirname)

	const possiblePaths = [
		path.join(scenario.dirname, "harmony_bridge.py"),
		path.join(scenario.dirname, "api", "transform", "harmony", "harmony_bridge.py"),
		path.resolve(scenario.dirname, "..", "..", "..", "..", "src", "api", "transform", "harmony", "harmony_bridge.py"),
		path.resolve(scenario.dirname, "..", "..", "harmony_bridge.py"),
	]

	console.log("Checking paths:")
	possiblePaths.forEach((testPath) => {
		const exists = fs.existsSync(testPath)
		console.log(`  ${testPath} - ${exists ? "EXISTS" : "NOT FOUND"}`)
	})
})
