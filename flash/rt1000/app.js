// SPDX-License-Identifier: MIT
import { prepareImage, program, blockCount } from "./protocol.js";
const button = document.querySelector("button");
const status = document.querySelector("output");
const meter = document.querySelector("progress");
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
if (!navigator.serial) {
	button.disabled = true;
	status.textContent = "Open this page in a browser with Web Serial support.";
}
button.onclick = async () => {
	button.disabled = true;
	meter.value = 0;
	let port, reader, writer, opened = false;
	try {
		port = await navigator.serial.requestPort();
		const response = await fetch("../../firmware/rt1000/release.json", {cache: "no-store"});
		if (!response.ok) throw Error("Release manifest unavailable");
		const info = await response.json();
		const file = await fetch(new URL(info.file, response.url));
		if (!file.ok) throw Error("Firmware unavailable");
		const bytes = new Uint8Array(await file.arrayBuffer());
		const hash = Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)), b => b.toString(16).padStart(2, "0")).join("");
		if (info.board !== "rt1000pro" || info.size !== bytes.length || hash !== info.sha256) throw Error("Firmware verification failed");
		const image = prepareImage(bytes);
		await port.open({baudRate:115200, dataBits:8, stopBits:1, parity:"none", flowControl:"none"});
		opened = true;
		reader = port.readable.getReader();
		writer = port.writable.getWriter();
		status.textContent = "Connecting to bootloader…";
		async function ack(ms) {
			let timer;
			try {
				const {value, done} = await Promise.race([reader.read(), new Promise((_, reject) => {
					timer = setTimeout(() => reject(Error("Bootloader response timed out")), ms);
				})]);
				if (done || value?.length !== 1 || value[0] !== 6) throw Error("Unexpected bootloader response");
			} finally { clearTimeout(timer); }
		}
		await program(image, packet => writer.write(packet), ack, sleep, n => {
			meter.value = n;
			status.textContent = `Writing block ${n} of ${blockCount}`;
		});
		status.textContent = "Image sent. Power-cycle the radio and check its startup screen.";
	} catch (err) { status.textContent = err.message; }
	finally {
		if (reader) { try { await reader.cancel(); } catch {} reader.releaseLock(); }
		if (writer) writer.releaseLock();
		if (opened) { try { await port.close(); } catch {} }
		button.disabled = !navigator.serial;
	}
};
