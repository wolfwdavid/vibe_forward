<script>
	import { TOOL_REGISTRY } from '$lib/constants/toolRegistry.js';
	import { sevClass } from '$lib/constants/colors.js';

	export let toolKey;
	export let result;

	$: headline = result.interpretation[0];
	$: explanation = result.interpretation[1];
	$: severity = result.interpretation[2];
	$: badgeClass = sevClass(result.score);
	$: statusPrefix = { good: 'Pass:', ok: 'Note:', warning: 'Warning:', critical: 'Alert:' }[severity] || '';
	$: icon = TOOL_REGISTRY[toolKey]?.icon || '';
	$: pct = Math.round(result.score * 100);
</script>

<article class="tool-card" role="region" aria-label="{result.label}: {pct}%, {headline}">
	<h4>{icon} {result.label}</h4>
	<span class="score-badge {badgeClass}">
		<span class="sr-only">{statusPrefix} </span>{headline}
	</span>
	<span class="score-value" aria-label="Score: {pct}%">{pct}%</span>
	<p>{explanation}</p>
	<details>
		<summary>View details</summary>
		<p><strong>Status:</strong> {result.status} | <strong>Time:</strong> {result.processing_time_ms.toFixed(1)}ms | <strong>Score:</strong> {result.score.toFixed(4)}</p>
		<p><strong>Recommendation:</strong> {result.recommendation}</p>
	</details>
</article>
