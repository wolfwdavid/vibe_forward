<script>
	import { enabledTools, toggleTool } from '$lib/stores/tools.js';

	export let toolKey;
	export let icon;
	export let label;

	$: checked = $enabledTools.has(toolKey);
</script>

<div class="tool-toggle">
	<input type="checkbox" id="tool_{toolKey}" {checked} on:change={() => toggleTool(toolKey)} />
	<label for="tool_{toolKey}">{icon} {label}</label>
</div>
