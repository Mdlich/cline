"use strict"
var __classPrivateFieldGet =
	(this && this.__classPrivateFieldGet) ||
	function (receiver, state, kind, f) {
		if (kind === "a" && !f) throw new TypeError("Private accessor was defined without a getter")
		if (typeof state === "function" ? receiver !== state || !f : !state.has(receiver))
			throw new TypeError("Cannot read private member from an object whose class did not declare it")
		return kind === "m" ? f : kind === "a" ? f.call(receiver) : f ? f.value : state.get(receiver)
	}
var _a, _Logger_output
Object.defineProperty(exports, "__esModule", { value: true })
exports.Logger = void 0
const host_provider_1 = require("@/hosts/host-provider")
const PostHogClientProvider_1 = require("../posthog/PostHogClientProvider")
/**
 * Simple logging utility for the extension's backend code.
 */
class Logger {
	constructor() {
		this.channelName = "Cline Dev Logger"
	}
	static error(message, error) {
		__classPrivateFieldGet(_a, _a, "m", _Logger_output).call(_a, "ERROR", message, error)
		PostHogClientProvider_1.errorService.logMessage(message, "error")
		error && PostHogClientProvider_1.errorService.logException(error)
	}
	static warn(message) {
		__classPrivateFieldGet(_a, _a, "m", _Logger_output).call(_a, "WARN", message)
		PostHogClientProvider_1.errorService.logMessage(message, "warning")
	}
	static log(message) {
		__classPrivateFieldGet(_a, _a, "m", _Logger_output).call(_a, "LOG", message)
	}
	static debug(message) {
		__classPrivateFieldGet(_a, _a, "m", _Logger_output).call(_a, "DEBUG", message)
	}
	static info(message) {
		__classPrivateFieldGet(_a, _a, "m", _Logger_output).call(_a, "INFO", message)
	}
	static trace(message) {
		__classPrivateFieldGet(_a, _a, "m", _Logger_output).call(_a, "TRACE", message)
	}
}
exports.Logger = Logger
;((_a = Logger),
	(_Logger_output = function _Logger_output(level, message, error) {
		let fullMessage = message
		if (error?.message) {
			fullMessage += ` ${error.message}`
		}
		host_provider_1.HostProvider.get().logToChannel(`${level} ${fullMessage}`)
		if (error?.stack) {
			console.log(`Stack trace:\n${error.stack}`)
		}
	}))
