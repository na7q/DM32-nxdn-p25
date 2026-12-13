// SPDX-License-Identifier: MIT
import { test } from "node:test";
import assert from "node:assert/strict";
import { empty, decode, encode, newContact, newChannel } from "../static/js/codeplug/model.js";
import { settingsForWrite, isRestrictedSnapshot, writeBaseline } from "../static/js/editor/files.js";
import { KV_ADDR } from "../static/js/codeplug/kv.js";
import { importTable } from "../static/js/codeplug/csv.js";
import { setKind } from "../static/js/codeplug/channelmodes.js";
import { m17Kind } from "../static/js/codeplug/mode_m17.js";

function imageWithList(n, withKey = false) {
	const m = empty();
	for (let i = 1; i <= 64; i++) m.contacts.push(newContact({ id: i, name: "TG" + i, type: "group" }));
	const list = { number: 1, name: "County", contacts: m.contacts.slice(0, n) };
	m.rxLists.push(list);
	m.channels.push(newChannel({ name: "County", mode: "dmr", rxList: list, contact: m.contacts[1] }));
	if (withKey) m.keyring = [{ alg: 0x24, id: 8, key: "AC".repeat(16), flags: 0 }];
	return encode(m);
}

test("restoring a reopened file replaces exactly its P25 overflow, preserving the radio key", () => {
	for (const [source, target] of [[64, 32], [32, 64], [33, 64]]) {
		const m = decode(imageWithList(source));
		const radio = imageWithList(target, true);
		const file = encode(m);
		assert.equal(settingsForWrite(file.bytes, radio.bytes, m, { fromRadio: false, stockAes: false }), null);
		const saved = decode(file);
		assert.equal(saved.channels[0].rxList, saved.rxLists[0]);
		assert.equal(saved.channels[0].contact.id, 2);
		assert.deepEqual(saved.rxLists[0].contacts.map(c => c.id), Array.from({ length: source }, (_, i) => i + 1));
		assert.deepEqual(saved.keyring, decode(radio).keyring);
	}
});

test("same-radio concurrent list changes survive an unrelated edit; unknown target formats reject overflow", () => {
	const m = decode(imageWithList(32));
	const radio = imageWithList(64, true);
	m.channels[0].name = "Rename";
	const file = encode(m);
	settingsForWrite(file.bytes, radio.bytes, m, { fromRadio: true, stockAes: false });
	assert.equal(decode(file).rxLists[0].contacts.length, 64);
	assert.deepEqual(decode(file).keyring, decode(radio).keyring);
	const foreign = decode(imageWithList(64));
	radio.bytes[KV_ADDR + 4] = 2;
	assert.throws(() => settingsForWrite(encode(foreign).bytes, radio.bytes, foreign, { fromRadio: false, stockAes: false }), RangeError);
});

test("a protected backup written to the unlocked radio preserves all installed AES-256 keys", () => {
	const source = decode(imageWithList(64));
	const radioModel = decode(imageWithList(32));
	radioModel.keyring = Array.from({ length: 16 }, (_, i) => ({
		alg: 0x25, id: i + 1, key: (i + 1).toString(16).padStart(2, "0").repeat(32), flags: 0,
	}));
	const radio = encode(radioModel);
	const backup = encode(source);
	backup.bytes.set(new TextEncoder().encode("PUB1"), KV_ADDR + 12);
	const reopened = decode(backup);
	assert.deepEqual(reopened.keyring, []);
	const file = encode(reopened);
	assert.equal(settingsForWrite(file.bytes, radio.bytes, reopened, { fromRadio: false, stockAes: false }), null);
	assert.deepEqual(decode(file).keyring, decode(radio).keyring);
});

test("restricted read refreshes the radio baseline and preserves keys across successive channel writes", async () => {
	const full = imageWithList(64, true);
	const publicImage = imageWithList(64);
	publicImage.bytes.set(new TextEncoder().encode("PUB1"), KV_ADDR + 12);
	assert.equal(isRestrictedSnapshot(publicImage.bytes), true);
	assert.equal(isRestrictedSnapshot(full.bytes), false);
	assert.equal(isRestrictedSnapshot(new Uint8Array()), false);
	const model = decode(publicImage);
	const ysf = newChannel({ name: "YSF test", rxHz: 433475000, txHz: 433475000 });
	setKind(model, ysf, 6);
	model.channels.push(ysf);
	const conn = { image: publicImage, imageRestricted: true };

	await assert.rejects(writeBaseline(conn, async () => { throw new Error("read refused"); }), /read refused/);
	assert.equal(conn.image, publicImage);
	assert.equal(conn.imageRestricted, true);

	let installed = full;
	for (const name of ["First edit", "Second edit"]) {
		model.channels[0].name = name;
		const file = encode(model);
		const editBase = file.clone();
		let calls = 0;
		const baseline = await writeBaseline(conn, async () => { calls++; return installed; }, true);
		assert.equal(calls, 1);
		assert.equal(conn.imageRestricted, false);
		assert.equal(settingsForWrite(file.bytes, baseline.bytes, model, { fromRadio: true, stockAes: false }), null);
		assert.deepEqual(decode(file).keyring, decode(full).keyring);
		assert.equal(decode(file).channels[0].name, name);
		assert.equal(decode(file).channels[1].kind, 6);
		assert.deepEqual(decode(editBase).keyring, []);
		installed = file;
		conn.image = file;
		model.base = editBase;
	}
	assert.equal(await writeBaseline(conn, () => assert.fail("ordinary cached read"), false), installed);
});

test("M17 service destinations survive CSV import and codeplug writes", () => {
	const csv = (dest) => "Name,Mode,RX Frequency,TX Frequency,M17 Destination\nEcho,M17,433.475,433.475," + dest + "\n";
	const model = empty();
	assert.deepEqual(importTable(model, csv("#parrot"), "channels").problems, []);
	assert.equal(decode(encode(model)).channels[0].params.dest, "#PARROT");
	for (const invalid of ["AB#CD", "##A", "#123456789"]) {
		assert.ok(importTable(empty(), csv(invalid), "channels").problems.length, invalid);
	}
	const warnings = [];
	const report = { warn: (field) => warnings.push(field) };
	m17Kind.validate({}, { can: 0, dest: "#PARROT" }, report);
	m17Kind.validate({}, { can: 0, dest: "A#B" }, report);
	m17Kind.settings.validate({ src: "#PARROT" }, report);
	assert.deepEqual(warnings, ["dest", "src"]);
});

test("an FM memory preserves its MDC unit ID and PTT timing through the shipped editor", () => {
    for (const aniSend of [0, 1, 2, 3]) {
        const model = empty();
        model.channels.push(newChannel({ name: "FM", mode: "fm", rxHz: 145500000, txHz: 145500000,
            aniType: 1, aniId: 0x1234, aniSend, aniDecode: true }));
        const [ch] = decode(encode(model)).channels;
        assert.deepEqual([ch.aniType, ch.aniId, ch.aniSend, ch.aniDecode], [1, 0x1234, aniSend, true]);
    }
});

test("portable copies contain only selected components and leave unit-owned memory and traffic keys out", async () => {
    const { cloneFile, readClone, readPrefs, applyPrefs } = await import("../static/js/editor/dm32clone.js");
    const full = imageWithList(32, true);
    full.bytes[0x10020] = 0x5A;
    const cp = await readClone(await cloneFile(null, full));
    assert.equal(cp.prefs, null);
    assert.equal(cp.image.bytes[0x10020], 0xFF);
    assert.equal(decode(cp.image).channels[0].name, "County");
    assert.equal(decode(cp.image).keyring.length, 0);
    const { KV_ADDR, KV_SIZE } = await import("../static/js/codeplug/kv.js");
    const stale = imageWithList(32, true);
    stale.bytes[KV_ADDR + KV_SIZE - 1] = 0xAB;
    const clean = await readClone(await cloneFile(null, stale));
    assert.equal(clean.image.bytes[KV_ADDR + KV_SIZE - 1], 0xFF);
    full.bytes[KV_ADDR + 8] ^= 1;
    await assert.rejects(cloneFile(null, full), /Cannot verify/);
    const fields = ["tot_s","tot_warn_s","bcl","roger_beep","tx_inhibit","scan_resume","scan_hold_s","scan_delay_ms","scan_dwell_ms","scan_priority","beep_level","key_beep","vox_level","vox_tail_ms","rx_save","rx_save_idle_s","battery_off_s","reply_s","dual_delay_ms","vox"];
    const view = Object.fromEntries(fields.map(k => [k, 0]));
    Object.assign(view, { bcl: "off", scan_resume: "time", vox: "off", reply_s: "codeplug" });
    let theme = 2;
    const link = { version: async () => ({board: "Baofeng DM-32UV"}), request: async (cmd, data) => {
        if (cmd === 9 && data[0] === 9) return new Uint8Array([0,0,0,0,255,...new TextEncoder().encode("settings.theme=" + theme)]);
        if (cmd === 10 && data[1] === 39) { theme = data[2]; return; }
        if (cmd === 9) return new Uint8Array([0,0,0,0,255,...new TextEncoder().encode(Object.entries(view).map(([k,v]) => "set."+k+"="+v).join("\n"))]);
        if (data[1] === 16) {
            assert.deepEqual([...data], [24,16,6,0]); view.rx_save = 6;
        } else {
            assert.deepEqual([...data], [24,11,42,0]); view.beep_level = 42;
        }
    }};
    const settings = await readPrefs(link);
    settings.beep_level = 42;
    settings.rx_save = 6;
    const only = await readClone(await cloneFile(settings, null));
    assert.equal(only.image, null);
    theme = 0;
    await applyPrefs(link, only.prefs);
    assert.equal(theme, 2);
    const {theme: oldTheme, ...legacy} = only.prefs;
    theme = 4;
    await applyPrefs(link, legacy);
    assert.equal(theme, 4);
    const green = await readClone(await cloneFile({...settings, theme: 5}, null));
    await applyPrefs(link, green.prefs);
    assert.equal(theme, 5);
    await assert.rejects(applyPrefs(link, {...settings, theme: 6}), /Invalid DM-32 theme/);
    assert.equal(theme, 5);
    assert.equal(view.beep_level, 42);
    assert.equal(view.rx_save, 6);
    link.version = async () => ({board: "Baofeng DM-36"});
    await assert.rejects(applyPrefs(link, settings), /DM-32UV/);
});


test("P25 CSV preserves transmit permission and independent hexadecimal NACs", async () => {
    const { empty, decode, encode } = await import("../static/js/codeplug/model.js");
    const { importTable, exportTable, parse } = await import("../static/js/codeplug/csv.js");
    for (const [rx, tx, allowed] of [["001", "293", true], ["F7E", "ABC", false]]) {
        const m = empty();
        const csv = "Name,Mode,RX Frequency,RX NAC,TX NAC,RX Only\nTest,P25,438.100," + [rx,tx,allowed ? "No" : "Yes"].join(",");
        assert.deepEqual(importTable(m, csv, "channels").problems, []);
        const src = decode(encode(m));
        const text = exportTable(src, "channels");
        const [headers, row] = parse(text);
        assert.equal(row[headers.indexOf("RX NAC")], rx);
        assert.equal(row[headers.indexOf("TX NAC")], tx);
        assert.equal(row[headers.indexOf("RX Only")], allowed ? "No" : "Yes");
        const dst = empty();
        assert.deepEqual(importTable(dst, text, "channels").problems, []);
        const ch = decode(encode(dst)).channels[0];
        assert.equal(ch.params.rxNac, parseInt(rx,16));
        assert.equal(ch.params.txNac, parseInt(tx,16));
        assert.equal(ch.tagTx, allowed);
    }
});
