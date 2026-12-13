// SPDX-License-Identifier: MIT
// Copyright (c) 2026 lyra XE1POC
import test from "node:test";
import assert from "node:assert/strict";
import { t3System } from "../static/js/codeplug/mode_t3.js";

test("ETSI group dialing is per system, opt-in, and preserves other options", () => {
    const s = t3System.newFields();
    assert.equal(s.dialGroups, false);
    assert.equal(t3System.fields().find(f => f.key === "dialGroups").type, "bool");
    const raw = t3System.encode(s, new Uint8Array());
    raw[6] |= 0x80;
    const orig = raw.slice();
    const enabled = t3System.encode({...s, dialGroups:true}, raw);
    assert.equal(enabled[6], 0xa0);
    assert.equal(t3System.decode(enabled).dialGroups, true);
    assert.deepEqual(t3System.encode(s, enabled), orig);
});
