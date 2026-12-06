// SPDX-License-Identifier: MIT
import { test } from "node:test";
import assert from "node:assert/strict";
import {
	availableModules, customFirmwareRelease, localBuildCommand, moduleEnabled, moduleOmissions,
} from "../static/js/flasher/custommodes.js";

const binaryModes = "DMR,FM,P25,NXDN,YSF,M17,DSTAR,APRS,MDC1200,RSSI_GRAPH";
const oldRelease = { variant: "full", version: "old", features: binaryModes };
const full = { variant: "full", version: "current", features: binaryModes + ",MONITOR_SCAN,CW", off: "SATELLITE_TLE" };
const monitor = { ...full, variant: "modes-monitor-scan", features: binaryModes + ",MONITOR_SCAN", off: "CW" };
const cw = { ...full, variant: "modes-cw", features: binaryModes + ",CW", off: "MONITOR_SCAN" };
const tools = { ...full, variant: "modes-monitor-scan-cw", features: binaryModes + ",MONITOR_SCAN,CW", off: "" };
const releases = [full, monitor, cw, tools];

test("new custom installations include Frequency Scan and Morse", () => {
	const omitted = moduleOmissions();
	assert.deepEqual(omitted, new Set(["satellite"]));
	assert.equal(customFirmwareRelease(releases, omitted), full);
	assert.equal(localBuildCommand(omitted), "python3 tools/build_current.py");
	assert.equal(availableModules([full]).find(([id]) => id === "monitor-scan")[1], "Frequency Scan");
	assert.equal(availableModules([full]).find(([id]) => id === "cw")[1], "Morse");
});

test("an existing custom image preserves omitted tools", () => {
	const omitted = moduleOmissions(oldRelease.off, oldRelease.features);
	assert.deepEqual(omitted, new Set(["monitor-scan", "cw", "satellite"]));
	assert.equal(customFirmwareRelease([oldRelease], omitted), oldRelease);
	assert.equal(customFirmwareRelease(releases, omitted), undefined);
	assert.equal(localBuildCommand(omitted), "python3 tools/build_current.py --without monitor-scan --without cw");
	assert.equal(availableModules([oldRelease]).some(([id]) => id === "monitor-scan" || id === "cw" || id === "satellite"), false);
	assert.deepEqual(availableModules([full]).filter(([id]) => id !== "satellite").slice(-2).map(([id]) => id), ["monitor-scan", "cw"]);
});

test("each tool is independent, and upgrades match the exact compiled switches", () => {
	for (const expected of releases) {
		const omitted = moduleOmissions(expected.off, expected.features);
		assert.equal(customFirmwareRelease([expected], omitted), expected);
	}
	const omitted = moduleOmissions([], tools.features);
	assert.equal(customFirmwareRelease([monitor, cw], omitted), undefined);
	assert.equal(localBuildCommand(omitted), "python3 tools/build_current.py");
});

test("existing dependencies still take effect when opting into the RX tools", () => {
	const omitted = new Set(["p25", "nxdn", "ysf", "aprs", "cw", "satellite"]);
	for (const mode of ["p25", "dstar", "m17", "mdc1200", "cw"]) assert.equal(moduleEnabled(mode, omitted), false);
	assert.equal(moduleEnabled("monitor-scan", omitted), true);
	assert.equal(localBuildCommand(omitted), "python3 tools/build_current.py --without p25 --without nxdn --without ysf --without aprs --without cw");
});


test("satellite selects the dedicated build and excludes M17 and D-STAR", () => {
	const satellite = { ...full, variant: "modes-p25-nxdn-ysf-satellite",
		features: "DMR,FM,P25,NXDN,YSF,APRS,MDC1200,RSSI_GRAPH,SATELLITE_TLE,MONITOR_SCAN,CW", off: "M17,DSTAR" };
	const omitted = moduleOmissions(full.off, full.features);
	omitted.delete("satellite");
	assert.equal(moduleEnabled("m17", omitted), false);
	assert.equal(moduleEnabled("dstar", omitted), false);
	assert.equal(customFirmwareRelease([full, satellite], omitted), satellite);
	assert.equal(localBuildCommand(omitted), "python3 tools/build_current.py --with satellite");
	assert.equal(availableModules([satellite]).at(-1)[0], "satellite");
});
