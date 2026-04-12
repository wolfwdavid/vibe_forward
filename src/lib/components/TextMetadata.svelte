<script>
	import MetricCard from './MetricCard.svelte';
	import { t } from '$lib/stores/locale.js';
	export let metadata;
</script>

<details>
	<summary>{$t('meta.title')}</summary>
	<div class="meta-grid">
		<MetricCard label={$t('meta.words')} value={metadata.word_count} />
		<MetricCard label={$t('meta.sentences')} value={metadata.sentence_count} />
		<MetricCard label={$t('meta.diversity')} value={metadata.lexical_diversity.toFixed(2)} />
		<MetricCard label={$t('meta.chars')} value={metadata.char_count} />
	</div>
	<div class="meta-signals">
		<div>
			<strong>{$t('meta.signals')}</strong><br />
			{#each [['citations', 'meta.citations'], ['urls', 'meta.urls'], ['numbers', 'meta.numbers'], ['quotes', 'meta.quotes']] as [key, tkey]}
				<strong>{metadata[`has_${key}`] ? '+' : '-'}</strong> {$t(tkey)}: {metadata[`has_${key}`] ? $t('meta.found') : $t('meta.notfound')}<br />
			{/each}
		</div>
		<div>
			<strong>{$t('meta.patterns')}</strong><br />
			{#each [['hedging', 'meta.hedging'], ['absolutes', 'meta.absolutes'], ['technical', 'meta.technical']] as [key, tkey]}
				<strong>{metadata[`has_${key}`] ? '+' : '-'}</strong> {$t(tkey)}: {metadata[`has_${key}`] ? $t('meta.detected') : $t('meta.notdetected')}<br />
			{/each}
		</div>
	</div>
</details>
