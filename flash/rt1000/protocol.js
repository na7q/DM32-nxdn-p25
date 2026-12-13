// SPDX-License-Identifier: MIT
// Radtel RT-1000 Pro UART bootloader. Packet layout matches tools/flash.py in the firmware repository.
export const appBase = 0x08002800;
export const blockSize = 1024;
export const blockCount = 246;
export function prepareImage(bytes) {
	if (bytes.length < 8 || bytes.length > blockCount * blockSize) throw Error("Invalid image size");
	const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
	const sp = view.getUint32(0, true);
	const reset = view.getUint32(4, true);
	if (sp < 0x20000000 || sp > 0x20060000 || !(reset & 1) ||
	    (reset & ~1) < appBase || (reset & ~1) >= appBase + bytes.length) throw Error("Invalid application vectors");
	const image = new Uint8Array(blockCount * blockSize);
	image.set(bytes);
	return image;
}
export function blockPacket(image, n) {
	const offset = n * blockSize;
	const packet = new Uint8Array(blockSize + 4);
	packet.set([0x57, (offset >>> 8) & 255, offset & 255]);
	packet.set(image.subarray(offset, offset + blockSize), 3);
	packet[packet.length - 1] = packet.reduce((sum, byte) => sum + byte, 0x52 + 0x54 + 1) & 255;
	return packet;
}
export async function program(image, write, readAck, sleep, progress) {
	if (image.length !== blockCount * blockSize) throw Error("Invalid prepared image");
	for (let i = 0; i < 3; i++) {
		await write(Uint8Array.of(0x39, 0x33, 5, 0x10, 0x28));
		await readAck(3000);
		await sleep(50);
	}
	await write(Uint8Array.of(0x39, 0x33, 5, 0x55, 0x6d));
	await readAck(10000);
	for (let n = 0; n < blockCount; n++) {
		await write(blockPacket(image, n));
		if (n + 1 < blockCount) await readAck(3000);
		progress(n + 1);
		await sleep(10);
	}
}
