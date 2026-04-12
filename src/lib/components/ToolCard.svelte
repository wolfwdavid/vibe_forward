<script>
	import { TOOL_REGISTRY } from '$lib/constants/toolRegistry.js';
	import { sevClass } from '$lib/constants/colors.js';
	import { t } from '$lib/stores/locale.js';

	export let toolKey;
	export let result;

	$: headline = result.interpretation[0];
	$: explanation = result.interpretation[1];
	$: severity = result.interpretation[2];
	$: badgeClass = sevClass(result.score);
	$: statusPrefix = { good: $t('tool.pass'), ok: $t('tool.note'), warning: $t('tool.warning'), critical: $t('tool.alert') }[severity] || '';
	$: icon = TOOL_REGISTRY[toolKey]?.icon || '';
	$: pct = Math.round(result.score * 100);
	$: label = $t(`tool.${toolKey}.label`);
</script>

<article class="tool-card" role="region" aria-label="{label}: {pct}%, {headline}">
	<h4>{icon} {label}</h4>
	<span class="score-badge {badgeClass}"><span class="sr-only">{statusPrefix} </span>{headline}</span>
	<span class="score-value" aria-label="{$t('tool.score')} {pct}%">{pct}%</span>
	<p>{explanation}</p>
	<details>
		<summary>{$t('tool.details')}</summary>
		<p><strong>{$t('tool.status')}</strong> {result.status} | <strong>{$t('tool.time')}</strong> {result.processing_time_ms.toFixed(1)}ms | <strong>{$t('tool.score')}</strong> {result.score.toFixed(4)}</p>
		<p><strong>{$t('tool.recommendation')}</strong> {result.recommendation}</p>
	</details>
</article>
