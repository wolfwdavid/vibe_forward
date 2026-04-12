import { writable, derived } from 'svelte/store';
import { TOOL_KEYS } from '$lib/constants/toolRegistry.js';

export const enabledTools = writable(new Set(TOOL_KEYS));

export const enabledToolCount = derived(enabledTools, $t => $t.size);

export const enabledToolList = derived(enabledTools, $t => [...$t]);

export function toggleTool(key) {
	enabledTools.update(set => {
		const next = new Set(set);
		if (next.has(key)) next.delete(key); else next.add(key);
		return next;
	});
}
