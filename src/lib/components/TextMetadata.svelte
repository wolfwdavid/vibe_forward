<script>
	import MetricCard from './MetricCard.svelte';

	export let metadata;

	const signals = [
		['Citations', 'has_citations'],
		['URLs', 'has_urls'],
		['Numbers/Data', 'has_numbers'],
		['Quotes', 'has_quotes'],
	];
	const patterns = [
		['Hedging language', 'has_hedging'],
		['Absolute claims', 'has_absolutes'],
		['Technical terms', 'has_technical'],
	];
</script>

<details>
	<summary>Input Text Analysis</summary>
	<div class="meta-grid">
		<MetricCard label="Words" value={metadata.word_count} />
		<MetricCard label="Sentences" value={metadata.sentence_count} />
		<MetricCard label="Lexical Diversity" value={metadata.lexical_diversity.toFixed(2)} />
		<MetricCard label="Characters" value={metadata.char_count} />
	</div>
	<div class="meta-signals">
		<div>
			<strong>Content Signals:</strong><br />
			{#each signals as [name, key]}
				<strong>{metadata[key] ? '+' : '-'}</strong> {name}: {metadata[key] ? 'Found' : 'Not found'}<br />
			{/each}
		</div>
		<div>
			<strong>Language Patterns:</strong><br />
			{#each patterns as [name, key]}
				<strong>{metadata[key] ? '+' : '-'}</strong> {name}: {metadata[key] ? 'Detected' : 'Not detected'}<br />
			{/each}
		</div>
	</div>
</details>
