<script>
	import { onMount, onDestroy } from 'svelte';
	import { theme } from '$lib/stores/theme.js';
	import { sevColor, chartText, chartMuted } from '$lib/constants/colors.js';

	export let toolResults;

	let chartDiv;
	let Plotly;

	async function render() {
		if (!chartDiv || !Plotly) return;
		const dark = $theme === 'dark';
		const items = Object.entries(toolResults).sort((a, b) => b[1].score - a[1].score);
		const labels = [], scores = [], colors = [], hover = [];
		for (const [, t] of items) {
			labels.push(t.label); scores.push(t.score * 100);
			colors.push(sevColor(t.score, dark));
			hover.push(`${t.label}: ${Math.round(t.score * 100)}% (${t.interpretation[0]})`);
		}
		Plotly.newPlot(chartDiv, [{
			type: 'bar', x: scores, y: labels, orientation: 'h',
			marker: { color: colors, line: { color: colors, width: 1.5 } },
			text: scores.map(s => Math.round(s) + '%'), textposition: 'outside',
			textfont: { size: 13, color: chartText(dark) }, hovertext: hover, hoverinfo: 'text'
		}], {
			xaxis: { range: [0, 110], title: { text: 'Score (%)', font: { size: 13, color: chartText(dark) } }, showgrid: true, gridcolor: 'rgba(100,100,100,0.15)', tickfont: { size: 11, color: chartMuted(dark) } },
			yaxis: { automargin: true, tickfont: { size: 12, color: chartText(dark) } },
			height: Math.max(300, labels.length * 45), margin: { l: 10, r: 40, t: 10, b: 40 },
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

<div bind:this={chartDiv} role="img" aria-label="All tool scores bar chart"></div>
