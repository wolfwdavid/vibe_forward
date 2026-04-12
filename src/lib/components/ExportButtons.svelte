<script>
	import { downloadFile, generateTxtReport, generateHtmlReport } from '$lib/utils/download.js';
	import { t } from '$lib/stores/locale.js';
	export let report;
</script>

<div class="export-row">
	<button class="export-btn" type="button" on:click={() => downloadFile('trust_report.txt', generateTxtReport(report), 'text/plain')}>{$t('export.txt')}</button>
	<button class="export-btn" type="button" on:click={() => downloadFile('trust_report.html', generateHtmlReport(report), 'text/html')}>{$t('export.html')}</button>
</div>
