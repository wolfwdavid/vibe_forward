<script>
	import MiniGaugeChart from './MiniGaugeChart.svelte';
	import ToolCard from './ToolCard.svelte';

	export let category;
	export let categoryScore;
	export let toolResults;
	export let catKey;
</script>

<div role="tabpanel" id="panel-{catKey}" aria-labelledby="tab-{catKey}">
	<p><strong>{category.description}</strong></p>

	{#if categoryScore !== undefined}
		<div style="max-width: 400px; margin: 0 auto;">
			<MiniGaugeChart score={categoryScore} label="{category.label} Score" />
		</div>
	{/if}

	{#each category.tools as tk}
		{#if toolResults[tk]}
			<ToolCard toolKey={tk} result={toolResults[tk]} />
		{/if}
	{/each}
</div>
