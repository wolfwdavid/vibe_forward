<script>
	import { onMount, onDestroy } from 'svelte';
	import { theme } from '$lib/stores/theme.js';
	import { sevColor, chartText, chartMuted } from '$lib/constants/colors.js';

	export let score;
	export let label;

	let chartDiv;
	let Plotly;

	async function render() {
		if (!chartDiv || !Plotly) return;
		const dark = $theme === 'dark';
		const c = sevColor(score, dark);
		Plotly.newPlot(chartDiv, [{
			type: 'indicator', mode: 'gauge+number',
			value: score * 100,
			number: { suffix: '%', font: { size: 28, color: c } },
			title: { text: `${label}: ${Math.round(score * 100)}%`, font: { size: 14, color: chartText(dark) } },
			gauge: {
				axis: { range: [0, 100], tickwidth: 1, tickfont: { size: 10, color: chartMuted(dark) } },
				bar: { color: c, thickness: 0.8 }, bgcolor: 'rgba(0,0,0,0)', borderwidth: 0,
				steps: [
					{ range: [0, 35], color: 'rgba(185,28,28,0.08)' }, { range: [35, 55], color: 'rgba(179,89,0,0.08)' },
					{ range: [55, 75], color: 'rgba(138,109,0,0.08)' }, { range: [75, 100], color: 'rgba(13,122,62,0.08)' }
				]
			}
		}], { height: 200, margin: { l: 15, r: 15, t: 45, b: 10 }, paper_bgcolor: 'rgba(0,0,0,0)', plot_bgcolor: 'rgba(0,0,0,0)' }, { responsive: true });
	}

	onMount(async () => {
		Plotly = (await import('plotly.js-basic-dist-min')).default;
		render();
	});

	$: if (Plotly) { score; label; $theme; render(); }

	onDestroy(() => { if (chartDiv && Plotly) Plotly.purge(chartDiv); });
</script>

<div bind:this={chartDiv} role="img" aria-label="{label}: {Math.round(score * 100)}%"></div>
