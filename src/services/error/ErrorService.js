"use strict"
Object.defineProperty(exports, "__esModule", { value: true })
exports.ErrorService = void 0
const pkg = require("../../../package.json")
const ClineError_1 = require("./ClineError")
const isDev = process.env.IS_DEV === "true"
class ErrorService {
	constructor(posthogProvider, _distinctId) {
		this.posthogProvider = posthogProvider
	}
	logException(error) {
		const errorDetails = {
			message: error.message,
			stack: error.stack,
			name: error.name,
			extension_version: pkg.version,
			is_dev: isDev,
		}
		if (error instanceof ClineError_1.ClineError) {
			Object.assign(errorDetails, {
				modelId: error.modelId,
				providerId: error.providerId,
				serialized_error: error.serialize(),
			})
		}
		this.posthogProvider.log("extension.error", {
			error_type: "exception",
			...errorDetails,
			timestamp: new Date().toISOString(),
		})
		console.error("[ErrorService] Logging", error)
	}
	logMessage(message, level = "log") {
		this.posthogProvider.log("extension.message", {
			message: message.substring(0, 500),
			level,
			extension_version: pkg.version,
			is_dev: isDev,
			timestamp: new Date().toISOString(),
		})
	}
	toClineError(rawError, modelId, providerId) {
		const transformed = ClineError_1.ClineError.transform(rawError, modelId, providerId)
		this.logException(transformed)
		return transformed
	}
}
exports.ErrorService = ErrorService
