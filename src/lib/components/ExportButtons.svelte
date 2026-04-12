<script>
	import { downloadFile, generateTxtReport, generateHtmlReport } from '$lib/utils/download.js';

	export let report;

	function downloadTxt() {
		downloadFile('trust_report.txt', generateTxtReport(report), 'text/plain');
	}
	function downloadHtml() {
		downloadFile('trust_report.html', generateHtmlReport(report), 'text/html');
	}
</script>

<div class="export-row">
	<button class="export-btn" type="button" on:click={downloadTxt}>Download Report (TXT)</button>
	<button class="export-btn" type="button" on:click={downloadHtml}>Download Report (HTML)</button>
</div>
