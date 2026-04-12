<script>
	import { onMount, onDestroy } from 'svelte';
	import { theme } from '$lib/stores/theme.js';
	import { chartText, chartMuted } from '$lib/constants/colors.js';

	export let toolResults;

	let chartDiv;
	let Plotly;

	async function render() {
		if (!chartDiv || !Plotly) return;
		const dark = $theme === 'dark';
		const labels = [], scores = [], hover = [];
		for (const t of Object.values(toolResults)) {
			labels.push(t.label.replace(/ /g, '<br>')); scores.push(t.score * 100);
			hover.push(`${t.label}: ${Math.round(t.score * 100)}%`);
		}
		labels.push(labels[0]); scores.push(scores[0]); hover.push(hover[0]);
		Plotly.newPlot(chartDiv, [{
			type: 'scatterpolar', r: scores, theta: labels, fill: 'toself',
			fillcolor: 'rgba(26,86,219,0.15)', line: { color: '#1a56db', width: 2.5 },
			marker: { size: 7, color: '#1a56db' }, hovertext: hover, hoverinfo: 'text'
		}], {
			polar: {
				radialaxis: { visible: true, range: [0, 100], tickfont: { size: 11, color: chartMuted(dark) }, gridcolor: 'rgba(100,100,100,0.15)' },
				angularaxis: { tickfont: { size: 11, color: chartText(dark) } }
			},
			height: 350, margin: { l: 60, r: 60, t: 40, b: 40 }, showlegend: false,
			paper_bgcolor: 'rgba(0,0,0,0)', plot_bgcolor: 'rgba(0,0,0,0)'
		}, { responsive: true });
	}

	onMount(async () => {
		Plotly = (await import('plotly.js-basic-dist-min')).default;
		render();
	});

	$: if (Plotly) { toolResults; $theme; render(); }

	onDestroy(() => { if (chartDiv && Plotly) Plotly.purge(chartDiv); });
</script>

<div bind:this={chartDiv} role="img" aria-label="Trust dimensions radar chart"></div>
