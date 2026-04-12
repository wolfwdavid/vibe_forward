<script>
	import { createEventDispatcher } from 'svelte';
	import { t } from '$lib/stores/locale.js';
	import { getPyodide } from '$lib/stores/pyodide.js';

	const dispatch = createEventDispatcher();
	const ACCEPTED = '.txt,.md,.html,.htm,.pdf';

	let dragover = false;
	let fileName = '';
	let status = '';
	let fileInput;

	function onDragOver(e) { e.preventDefault(); dragover = true; }
	function onDragLeave() { dragover = false; }
	function onDrop(e) { e.preventDefault(); dragover = false; const file = e.dataTransfer?.files?.[0]; if (file) processFile(file); }
	function onFileSelect(e) { const file = e.target.files?.[0]; if (file) processFile(file); }

	async function processFile(file) {
		fileName = file.name;
		status = $t('upload.reading');
		const ext = file.name.split('.').pop().toLowerCase();
		try {
			let text = '';
			if (ext === 'txt' || ext === 'md') { text = await readAsText(file); }
			else if (ext === 'html' || ext === 'htm') { text = stripHtml(await readAsText(file)); }
			else if (ext === 'pdf') { text = await extractPdfText(file); }
			else { status = $t('upload.error.type'); return; }
			text = text.trim();
			if (!text) { status = $t('upload.error.empty'); return; }
			status = `${text.split(/\s+/).length} words — ${fileName}`;
			dispatch('extracted', { text, fileName });
		} catch (err) { status = $t('upload.error.read') + err.message; }
	}

	function readAsText(file) { return new Promise((res, rej) => { const r = new FileReader(); r.onload = () => res(r.result); r.onerror = () => rej(r.error); r.readAsText(file); }); }

	function stripHtml(html) {
		const doc = new DOMParser().parseFromString(html, 'text/html');
		doc.querySelectorAll('script, style, nav, footer, header').forEach(el => el.remove());
		const article = doc.querySelector('article') || doc.querySelector('main') || doc.body;
		return article?.textContent?.replace(/\s+/g, ' ') || '';
	}

	async function extractPdfText(file) {
		// Step 1: Try pypdf (fast, works for text-based PDFs)
		const pyodide = getPyodide();
		if (pyodide) {
			try {
				try {
					pyodide.runPython("import pypdf");
				} catch {
					status = 'Installing PDF reader (one-time)...';
					await pyodide.loadPackage('micropip');
					const micropip = pyodide.pyimport('micropip');
					await micropip.install('pypdf');
				}

				const bytes = new Uint8Array(await file.arrayBuffer());
				pyodide.globals.set('_pdf_bytes', pyodide.toPy(bytes));
				const text = pyodide.runPython(`
import io, re
from pypdf import PdfReader
reader = PdfReader(io.BytesIO(bytes(_pdf_bytes)))
pages_text = []
for page in reader.pages:
    t = page.extract_text()
    if t:
        pages_text.append(t)
result = ' '.join(pages_text)
result = re.sub(r'\\s+', ' ', result).strip()
result
`);
				pyodide.globals.delete('_pdf_bytes');
				if (text && text.trim().length > 20) return text;
			} catch (e) {
				console.warn('pypdf extraction failed:', e);
			}
		}

		// Step 2: Fall back to OCR (for scanned/image PDFs)
		if (window.pdfjsLib && window.Tesseract) {
			try {
				return await ocrPdf(file);
			} catch (e) {
				console.error('OCR failed:', e);
			}
		}
		return '';
	}

	async function ocrPdf(file) {
		status = 'Scanned PDF detected. Running OCR (this may take 30-60 seconds)...';
		const bytes = await file.arrayBuffer();
		const pdf = await window.pdfjsLib.getDocument({ data: bytes }).promise;
		const numPages = pdf.numPages;
		const pageTexts = [];

		for (let i = 1; i <= numPages; i++) {
			status = `Running OCR on page ${i} of ${numPages}...`;
			const page = await pdf.getPage(i);
			const viewport = page.getViewport({ scale: 2.0 });
			const canvas = document.createElement('canvas');
			canvas.width = viewport.width;
			canvas.height = viewport.height;
			const ctx = canvas.getContext('2d');
			await page.render({ canvasContext: ctx, viewport }).promise;

			const { data: { text } } = await window.Tesseract.recognize(canvas, 'eng', {
				logger: m => {
					if (m.status === 'recognizing text') {
						status = `OCR page ${i}/${numPages}: ${Math.round(m.progress * 100)}%`;
					}
				}
			});
			pageTexts.push(text);
		}

		return pageTexts.join(' ').replace(/\s+/g, ' ').trim();
	}
</script>

<div class="upload-zone" class:dragover role="region" aria-label={$t('upload.aria')} on:dragover={onDragOver} on:dragleave={onDragLeave} on:drop={onDrop}>
	<input bind:this={fileInput} type="file" accept={ACCEPTED} id="file-upload" class="sr-only" on:change={onFileSelect} aria-describedby="upload-status" />
	<p class="upload-prompt">{$t('upload.prompt')} <label for="file-upload" class="upload-link">{$t('upload.browse')}</label></p>
	<p class="upload-formats">{$t('upload.formats')}</p>
	{#if status}<p id="upload-status" class="upload-status" role="status" aria-live="polite">{status}</p>{/if}
</div>
