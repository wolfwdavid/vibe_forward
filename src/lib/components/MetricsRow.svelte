<script>
	import MetricCard from './MetricCard.svelte';
	import { t } from '$lib/stores/locale.js';
	export let report;
</script>

<div class="metrics-row" role="group" aria-label={$t('metrics.aria')}>
	<MetricCard label={$t('metrics.trust')} value="{Math.round(report.composite_score * 100)}%" />
	<MetricCard label={$t('metrics.tools')} value="{report.tools_succeeded}/{report.tools_run}" />
	<MetricCard label={$t('metrics.issues')} value="{report.issues_found}" />
	<MetricCard label={$t('metrics.time')} value="{Math.round(report.total_processing_ms)}ms" />
</div>
