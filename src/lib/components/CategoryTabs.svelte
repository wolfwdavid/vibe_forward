<script>
	import { CATEGORIES } from '$lib/constants/toolRegistry.js';
	import CategoryPanel from './CategoryPanel.svelte';

	export let report;

	const catKeys = Object.keys(CATEGORIES);
	let activeTab = catKeys[0];

	function switchTab(key) {
		activeTab = key;
	}

	function onKeydown(e) {
		const idx = catKeys.indexOf(activeTab);
		let next = -1;
		if (e.key === 'ArrowRight' || e.key === 'ArrowDown') next = (idx + 1) % catKeys.length;
		else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') next = (idx - 1 + catKeys.length) % catKeys.length;
		else if (e.key === 'Home') next = 0;
		else if (e.key === 'End') next = catKeys.length - 1;
		if (next >= 0) {
			e.preventDefault();
			activeTab = catKeys[next];
			document.getElementById(`tab-${catKeys[next]}`)?.focus();
		}
	}
</script>

<div class="tab-list" role="tablist" aria-label="Trust Categories" on:keydown={onKeydown}>
	{#each catKeys as ck, i}
		<button
			class="tab-btn"
			role="tab"
			id="tab-{ck}"
			aria-controls="panel-{ck}"
			aria-selected={activeTab === ck}
			tabindex={activeTab === ck ? 0 : -1}
			on:click={() => switchTab(ck)}
		>
			{CATEGORIES[ck].icon} {CATEGORIES[ck].label}
		</button>
	{/each}
</div>

{#each catKeys as ck}
	{#if activeTab === ck}
		<CategoryPanel
			catKey={ck}
			category={CATEGORIES[ck]}
			categoryScore={report.category_scores[ck]}
			toolResults={report.tool_results}
		/>
	{/if}
{/each}
