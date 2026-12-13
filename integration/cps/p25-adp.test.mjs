// SPDX-License-Identifier: MIT
import { test } from "node:test";
import assert from "node:assert/strict";
import { empty, encode, decode, newChannel } from "../static/js/codeplug/model.js";
import { setKind, validKeyHex, withoutSecrets } from "../static/js/codeplug/channelmodes.js";
import { bulkColumns, channelForm } from "../static/js/editor/views.js";


test("P25 ADP uses a dedicated five-byte key and preserves conventional and trunked selections", () => {
	const m = empty();
	m.keyring = [{ alg: 0xAA, id: 0xFFFF, key: "0123456789" }, { alg: 0x84, id: 0xFFFF, key: "AA".repeat(32) }];
	assert.equal(validKeyHex(0xAA, "0123456789"), true);
	assert.equal(validKeyHex(0xAA, "01234567"), false);
	for (const kind of [2, 3]) {
		const ch = newChannel({ name: "ADP", rxHz: 433000000, txHz: 433000000 });
		setKind(m, ch, kind);
		m.channels.push(ch);
		const field = channelForm(m, (s) => s, { features: "P25,P25_TRUNK,P25_ADP" })
			.find((f) => f.key === `k${kind}.encryption`);
		assert.ok(field.options(ch).some(([id]) => id === "adp:65535"));
		field.set(ch, "adp:65535");
		assert.equal(field.get(ch), "adp:65535");
		if (kind === 3) assert.equal(ch.tagTx, false);
	}
	const image = encode(m);
	for (const ch of decode(image).channels) {
		assert.equal(ch.params.adp, true);
		assert.equal(ch.params.aes, false);
		assert.equal(ch.params.keyId, 65535);
	}
	withoutSecrets(image.bytes);
	assert.deepEqual(decode(image).keyring, []);
});

test("Bulk AES clear preserves P25 ADP and an explicit AES choice replaces it", () => {
	const m = empty();
	m.keyring = [{ alg: 0x84, id: 7, key: "AA".repeat(32) }];
	const ch = newChannel({ name: "Test" });
	setKind(m, ch, 2);
	ch.params = { aes: false, adp: true, keyId: 5 };
	const field = bulkColumns("channels", m, (s) => s, { rows: [ch] }).find((c) => c.key === "bulkAes");
	field.set(ch, null);
	assert.deepEqual(ch.params, { aes: false, adp: true, keyId: 5 });
	field.set(ch, 7);
	assert.deepEqual(ch.params, { aes: true, des: false, keyId: 7 });
});
