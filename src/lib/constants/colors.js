export function sevColor(score, isDark) {
	const colors = isDark
		? { good: '#4ade80', ok: '#fbbf24', warning: '#fb923c', critical: '#f87171' }
		: { good: '#0d7a3e', ok: '#8a6d00', warning: '#b35900', critical: '#b91c1c' };
	if (score >= 0.7) return colors.good;
	if (score >= 0.5) return colors.ok;
	if (score >= 0.35) return colors.warning;
	return colors.critical;
}

export function sevClass(score) {
	if (score >= 0.7) return 'score-good';
	if (score >= 0.5) return 'score-ok';
	if (score >= 0.35) return 'score-warning';
	return 'score-critical';
}

export function chartText(isDark) {
	return isDark ? '#e2e2e8' : '#1a1a2e';
}

export function chartMuted(isDark) {
	return isDark ? '#a1a1b5' : '#4a4a5a';
}
