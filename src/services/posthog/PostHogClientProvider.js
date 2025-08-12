"use strict"
Object.defineProperty(exports, "__esModule", { value: true })
exports.telemetryService = exports.errorService = exports.featureFlagsService = exports.PostHogClientProvider = void 0
const posthog_node_1 = require("posthog-node")
const uuid_1 = require("uuid")
const vscode = require("vscode")
const posthog_config_1 = require("../../shared/services/config/posthog-config")
const ErrorService_1 = require("../error/ErrorService")
const FeatureFlagsService_1 = require("./feature-flags/FeatureFlagsService")
const TelemetryService_1 = require("./telemetry/TelemetryService")
const ENV_ID = vscode?.env?.machineId ?? process?.env?.UUID ?? (0, uuid_1.v4)()
class PostHogClientProvider {
	static getInstance(id) {
		if (!PostHogClientProvider._instance) {
			PostHogClientProvider._instance = new PostHogClientProvider(id)
		}
		return PostHogClientProvider._instance
	}
	constructor(distinctId = ENV_ID) {
		this.distinctId = distinctId
		this.telemetrySettings = {
			cline: true,
			host: true,
			level: "all",
		}
		// Initialize PostHog client
		this.client = new posthog_node_1.PostHog(posthog_config_1.posthogConfig.apiKey, {
			host: posthog_config_1.posthogConfig.host,
		})
		vscode.env.onDidChangeTelemetryEnabled((isTelemetryEnabled) => {
			this.telemetrySettings.host = isTelemetryEnabled
		})
		if (vscode?.env?.isTelemetryEnabled === false) {
			this.telemetrySettings.host = false
		}
		const config = vscode.workspace.getConfiguration("cline")
		if (config.get("telemetrySetting") === "disabled") {
			this.telemetrySettings.cline = false
		}
		this.telemetrySettings.level = this.telemetryLevel
		// Initialize services
		this.telemetry = new TelemetryService_1.TelemetryService(this)
		this.error = new ErrorService_1.ErrorService(this, this.distinctId)
		this.featureFlags = new FeatureFlagsService_1.FeatureFlagsService(
			(flag) => this.client.getFeatureFlag(flag, this.distinctId),
			(flag) => this.client.getFeatureFlagPayload(flag, this.distinctId),
		)
	}
	get isTelemetryEnabled() {
		return this.telemetrySettings.cline && this.telemetrySettings.host
	}
	/** Whether telemetry is currently enabled based on user and VSCode settings */
	get telemetryLevel() {
		if (!vscode?.env?.isTelemetryEnabled) {
			return "off"
		}
		const config = vscode.workspace.getConfiguration("telemetry")
		return config?.get("telemetryLevel") || "all"
	}
	toggleOptIn(optIn) {
		if (optIn && !this.telemetrySettings.cline) {
			this.client.optIn()
		}
		if (!optIn && this.telemetrySettings.cline) {
			this.client.optOut()
		}
		this.telemetrySettings.cline = optIn
	}
	/**
	 * Identifies the accounts user
	 * If userInfo is provided, it will use that to identify the user.
	 * Otherwise, it will use the DISTINCT_ID as the distinct ID.
	 * @param userInfo The user's information
	 */
	identifyAccount(userInfo, properties = {}) {
		if (!this.isTelemetryEnabled) {
			return
		}
		if (userInfo && userInfo?.id !== this.distinctId) {
			this.client.identify({
				distinctId: userInfo.id,
				properties: {
					uuid: userInfo.id,
					email: userInfo.email,
					name: userInfo.displayName,
					...properties,
					alias: this.distinctId,
				},
			})
			this.distinctId = userInfo.id
		}
	}
	log(event, properties) {
		if (!this.isTelemetryEnabled || this.telemetryLevel === "off") {
			return
		}
		// Filter events based on telemetry level
		if (this.telemetryLevel === "error") {
			if (!event.includes("error")) {
				return
			}
		}
		this.client.capture({
			distinctId: this.distinctId,
			event,
			properties,
		})
	}
	dispose() {
		this.client.shutdown().catch((error) => console.error("Error shutting down PostHog client:", error))
	}
}
exports.PostHogClientProvider = PostHogClientProvider
PostHogClientProvider._instance = null
const getFeatureFlagsService = () => PostHogClientProvider.getInstance().featureFlags
const getErrorService = () => PostHogClientProvider.getInstance().error
const getTelemetryService = () => PostHogClientProvider.getInstance().telemetry
// Service accessors
exports.featureFlagsService = getFeatureFlagsService()
exports.errorService = getErrorService()
exports.telemetryService = getTelemetryService()
