<script>
	import { t } from '$lib/stores/locale.js';
	export let recommendations;
</script>

{#if recommendations.length > 0}
	<hr />
	<h2>{$t('recs.title')}</h2>
	<div role="list" aria-label={$t('recs.aria')}>
		{#each recommendations as rec, i}
			<div class="rec-card" role="listitem" aria-label="{$t('recs.title')} {i + 1}">{@html rec}</div>
		{/each}
	</div>
{/if}
