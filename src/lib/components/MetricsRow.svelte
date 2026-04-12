<script>
	import MetricCard from './MetricCard.svelte';
	export let report;
</script>

<div class="metrics-row" role="group" aria-label="Key Metrics">
	<MetricCard label="Trust Score" value="{Math.round(report.composite_score * 100)}%" />
	<MetricCard label="Tools Run" value="{report.tools_succeeded}/{report.tools_run}" />
	<MetricCard label="Issues Found" value="{report.issues_found}" />
	<MetricCard label="Processing Time" value="{Math.round(report.total_processing_ms)}ms" />
</div>
