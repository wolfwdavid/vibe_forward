<script>
	import { locale, setLocale, t } from '$lib/stores/locale.js';
	import { LANGUAGES } from '$lib/i18n/translations.js';
</script>

<div class="input-section" style="margin:0;">
	<label for="lang-select">{$t('sidebar.language')}</label>
	<select id="lang-select" value={$locale} on:change={(e) => setLocale(e.target.value)}>
		{#each LANGUAGES as lang}
			<option value={lang.code}>{lang.native}</option>
		{/each}
	</select>
</div>
