<script>
	export let recommendations;
</script>

{#if recommendations.length > 0}
	<hr />
	<h2>Recommendations</h2>
	<div role="list" aria-label="Improvement recommendations">
		{#each recommendations as rec, i}
			<div class="rec-card" role="listitem" aria-label="Recommendation {i + 1}">{@html rec}</div>
		{/each}
	</div>
{/if}
