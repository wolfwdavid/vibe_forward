<script>
	import SkipNav from '$lib/components/SkipNav.svelte';
	import LoadingOverlay from '$lib/components/LoadingOverlay.svelte';
	import SidebarToggle from '$lib/components/SidebarToggle.svelte';
	import Sidebar from '$lib/components/Sidebar.svelte';
	import HeroSection from '$lib/components/HeroSection.svelte';
	import InputSection from '$lib/components/InputSection.svelte';
	import ProgressBar from '$lib/components/ProgressBar.svelte';
	import MetricsRow from '$lib/components/MetricsRow.svelte';
	import ChartsRow from '$lib/components/ChartsRow.svelte';
	import CategoryTabs from '$lib/components/CategoryTabs.svelte';
	import BarChart from '$lib/components/BarChart.svelte';
	import RecommendationsList from '$lib/components/RecommendationsList.svelte';
	import TextMetadata from '$lib/components/TextMetadata.svelte';
	import ExportButtons from '$lib/components/ExportButtons.svelte';
	import { reportData } from '$lib/stores/analysis.js';
	import { t } from '$lib/stores/locale.js';

	let sidebarCollapsed = false;
</script>

<SkipNav />
<LoadingOverlay />
<SidebarToggle bind:collapsed={sidebarCollapsed} />
<Sidebar collapsed={sidebarCollapsed} />

<main id="main-content" aria-label={$t('page.main.aria')}>
	<HeroSection />
	<InputSection />
	<ProgressBar />

	{#if $reportData}
		<hr />
		<MetricsRow report={$reportData} />
		<ChartsRow report={$reportData} />
		<hr />
		<CategoryTabs report={$reportData} />
		<hr />
		<h2>{$t('charts.bar.title')}</h2>
		<BarChart toolResults={$reportData.tool_results} />
		<RecommendationsList recommendations={$reportData.recommendations} />
		<TextMetadata metadata={$reportData.text_metadata} />
		<hr />
		<ExportButtons report={$reportData} />
	{/if}
</main>
