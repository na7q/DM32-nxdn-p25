// SPDX-License-Identifier: MIT

export async function loadReleaseCatalog(root, fresh = false) {
	// The deployment catalog advertises the matching fork firmware.
	const results = await Promise.allSettled([root].map(async (releaseRoot) => {
		const query = fresh ? `?check=${Date.now()}` : "";
		const res = await fetch(`${releaseRoot}data/releases.json${query}`, {
			cache: fresh ? "no-store" : "default",
			signal: AbortSignal.timeout(4500),
		});
		if (!res.ok) throw new Error(`releases.json: HTTP ${res.status}`);
		const { releases } = await res.json();
		if (!Array.isArray(releases)) throw new Error("Invalid firmware catalog");
		return { releases, releaseRoot };
	}));
	const catalogs = results.filter((result) => result.status === "fulfilled").map((result) => result.value);
	if (!catalogs.length) throw results[0].reason;

	const latest = new Map();
	for (const { releases, releaseRoot } of catalogs) {
		const byRadio = new Map();
		for (const release of releases) {
			if (!byRadio.has(release.board)) byRadio.set(release.board, []);
			byRadio.get(release.board).push(release);
		}
		for (const [radio, presets] of byRadio) {
			// Keep a model's presets and their download origin together. Identical catalogs favor Pages.
			const time = (presets.find((preset) => !preset.variant || preset.variant === "full") ?? presets[0]).git_time || 0;
			const current = latest.get(radio);
			if (!current || time > current.time || (time === current.time && presets.length > current.presets.length)) {
				latest.set(radio, { time, presets, releaseRoot });
			}
		}
	}
	return [...latest.values()].flatMap(({ presets, releaseRoot }) =>
		presets.map((preset) => ({ ...preset, releaseRoot })));
}
