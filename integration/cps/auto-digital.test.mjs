// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2026 lyra XE1POC
import test from "node:test";
import assert from "node:assert/strict";
import { empty, newChannel, encode, decode } from "../static/js/codeplug/model.js";
import { setKind } from "../static/js/codeplug/channelmodes.js";
import { kindRow } from "../static/js/codeplug/modes.js";

test("AUTO channel round trips in the deployed editor with a receive-only stock record", () => {
	assert.equal(kindRow(11).feature, "AUTO_DIGITAL");
	const model = empty();
	const channel = newChannel({ name: "AUTO test", rxHz: 451000000, txHz: 451000000, rxOnly: false });
	model.channels.push(channel);
	setKind(model, channel, 11);
	assert.equal(channel.rxOnly, true);
	assert.equal(channel.tagTx, false);
	const result = decode(encode(model)).channels.find(c => c.name === "AUTO test");
	assert.equal(result.kind, 11);
	assert.equal(result.rxOnly, true);
	assert.equal(result.rxHz, 451000000);
});
