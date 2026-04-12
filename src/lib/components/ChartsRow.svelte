<script>
	import GaugeChart from './GaugeChart.svelte';
	import RadarChart from './RadarChart.svelte';

	export let report;
</script>

<div class="charts-row">
	<div class="chart-container">
		<GaugeChart score={report.composite_score} label={report.trust_label} />
		<p class="chart-description">{report.trust_description}</p>
	</div>
	<div class="chart-container">
		<RadarChart toolResults={report.tool_results} />
	</div>
</div>
