<script>
	import { downloadFile, generateTxtReport, generateHtmlReport, downloadPdfReport } from '$lib/utils/download.js';
	import { t } from '$lib/stores/locale.js';
	export let report;

	function onPdf() {
		try {
			downloadPdfReport(report);
		} catch (e) {
			alert('PDF library failed to load. Please refresh and try again.');
		}
	}
</script>

<div class="export-row">
	<button class="export-btn" type="button" on:click={() => downloadFile('trust_report.txt', generateTxtReport(report), 'text/plain')}>{$t('export.txt')}</button>
	<button class="export-btn" type="button" on:click={() => downloadFile('trust_report.html', generateHtmlReport(report), 'text/html')}>{$t('export.html')}</button>
	<button class="export-btn" type="button" on:click={onPdf}>{$t('export.pdf')}</button>
</div>
