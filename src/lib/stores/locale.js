import { writable, derived } from 'svelte/store';
import { browser } from '$app/environment';
import { translations, LANGUAGES, getTranslation } from '$lib/i18n/translations.js';

function getInitialLocale() {
	if (!browser) return 'en';
	const saved = localStorage.getItem('locale');
	if (saved && translations[saved]) return saved;
	// Try browser language
	const nav = navigator.language?.slice(0, 2);
	if (nav && translations[nav]) return nav;
	return 'en';
}

export const locale = writable(getInitialLocale());

export function setLocale(code) {
	locale.set(code);
}

// Persist to localStorage
if (browser) {
	locale.subscribe(value => {
		localStorage.setItem('locale', value);
		// Set dir attribute for RTL (Arabic)
		const lang = LANGUAGES.find(l => l.code === value);
		document.documentElement.lang = value;
		document.documentElement.dir = lang?.dir || 'ltr';
	});
}

// Reactive translation store — returns a function t(key)
export const t = derived(locale, $locale => {
	return (key) => getTranslation($locale, key);
});

// Current text direction
export const dir = derived(locale, $locale => {
	const lang = LANGUAGES.find(l => l.code === $locale);
	return lang?.dir || 'ltr';
});
