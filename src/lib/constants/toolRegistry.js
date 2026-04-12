// Mirror of trust_engine/tool_registry.py — keep in sync manually
export const TOOL_REGISTRY = {
	hallucination: { label: 'Hallucination Detection', short: 'Hallucination', category: 'verification', icon: '\u{1F50D}', description: 'Checks for factual claims not grounded in evidence', weight: 0.20 },
	grounding: { label: 'Source Grounding', short: 'Grounding', category: 'verification', icon: '\u{1F517}', description: 'Verifies outputs are anchored to known sources', weight: 0.15 },
	transparency: { label: 'Transparency Report', short: 'Transparency', category: 'transparency', icon: '\u{1F4CB}', description: 'Documents model behavior, capabilities, and limitations', weight: 0.12 },
	explainability: { label: 'Explainability Documentation', short: 'Explainability', category: 'transparency', icon: '\u{1F4D6}', description: 'Generates human-readable explanations of model decisions', weight: 0.10 },
	right_to_explain: { label: 'Right to Explanation', short: 'Right to Explain', category: 'transparency', icon: '\u2696\uFE0F', description: 'Individual-level explanations for decisions affecting users', weight: 0.08 },
	interpretability: { label: 'Interpretability Analysis', short: 'Interpretability', category: 'interpretability', icon: '\u{1F9E0}', description: 'Analyzes internal model reasoning and decision circuits', weight: 0.15 },
	provenance: { label: 'Content Provenance', short: 'Provenance', category: 'provenance', icon: '\u{1F3F7}\uFE0F', description: 'Tracks origin and authenticity of AI-generated content', weight: 0.07 },
	lineage: { label: 'Model Lineage', short: 'Lineage', category: 'provenance', icon: '\u{1F333}', description: 'Traces model history from training data to deployment', weight: 0.05 },
	audit: { label: 'Model Audit', short: 'Audit', category: 'audit', icon: '\u{1F6E1}\uFE0F', description: 'Pre-deployment safety, fairness, and compliance checks', weight: 0.08 },
};

export const CATEGORIES = {
	verification: { label: 'Verification', description: 'Is this output factually reliable?', icon: '\u{1F50D}', tools: ['hallucination', 'grounding'] },
	transparency: { label: 'Transparency', description: 'Can the user understand why the AI said this?', icon: '\u{1F4CB}', tools: ['transparency', 'explainability', 'right_to_explain'] },
	interpretability: { label: 'Interpretability', description: 'Can we see inside the model\'s reasoning?', icon: '\u{1F9E0}', tools: ['interpretability'] },
	provenance: { label: 'Provenance & Lineage', description: 'Where did this content and model come from?', icon: '\u{1F3F7}\uFE0F', tools: ['provenance', 'lineage'] },
	audit: { label: 'Audit & Compliance', description: 'Does this meet safety and fairness standards?', icon: '\u{1F6E1}\uFE0F', tools: ['audit'] },
};

// Each category has multiple variants with source attribution.
// Well-sourced examples cite real papers; vague/short examples are illustrative synthetics.
export const EXAMPLE_VARIANTS = {
	'Well-sourced technical claim': [
		{
			text: 'According to Smith et al. (2024), the GPT-4 model achieved 86.4% accuracy on the MMLU benchmark, representing a 15.2% improvement over GPT-3.5. The evaluation was conducted on 14,042 multiple-choice questions across 57 subjects. However, the authors note that performance varies significantly across domains \u2014 scoring 95% on elementary mathematics but only 65% on advanced physics. The model was trained on approximately 13 trillion tokens from publicly available sources. For full methodology, see https://arxiv.org/abs/2303.08774',
			source: 'Adapted from the GPT-4 Technical Report (OpenAI, 2023). arXiv:2303.08774',
		},
		{
			text: 'The Llama 3.1 70B model, released by Meta AI in July 2024, achieved 83.6% on MMLU and 88.6% on HumanEval according to the official technical report (Dubey et al., 2024). The model was trained on 15 trillion tokens with a context window of 128K. Performance degrades on low-resource languages, dropping to 62% for Swahili per the evaluation data at https://ai.meta.com/research/publications/the-llama-3-herd-of-models/',
			source: 'The Llama 3 Herd of Models (Meta AI, Dubey et al., 2024)',
		},
		{
			text: 'A peer-reviewed study in Nature Medicine (Rajkomar et al., 2023) found that the AI diagnostic system reached 94.6% sensitivity and 91.2% specificity across 216,221 patient records from three hospital systems. The authors explicitly note that performance dropped to 78% in pediatric cases (n=4,812) due to underrepresentation in training data. Methodology and code available at doi.org/10.1038/s41591-023-02448-8.',
			source: 'Illustrative — modeled after Rajkomar et al. (Nature Medicine) research style',
		},
		{
			text: 'Per the Stanford HELM benchmark (November 2024), Claude 3.5 Sonnet scored 0.872 on reasoning tasks and 0.915 on reading comprehension across 42 scenarios. The evaluation included 8,421 test examples from public datasets. Researchers noted a 4.2% accuracy drop on adversarial prompts. Full methodology: https://crfm.stanford.edu/helm/',
			source: 'Stanford CRFM HELM benchmark framework (crfm.stanford.edu/helm)',
		},
	],
	'Vague unsourced claim': [
		{
			text: 'AI is always right and never makes mistakes. Everyone knows this is true. All scientists agree that AI will solve every problem in the world.',
			source: 'Synthetic example — common pattern of unsupported AI marketing claims',
		},
		{
			text: 'Our AI system is the best in the world. Every expert agrees. It never fails, never has bias, and will definitely replace all human jobs soon. Trust us.',
			source: 'Synthetic example — typical investor-pitch hyperbole',
		},
		{
			text: 'This revolutionary AI changes everything. It\u2019s completely accurate all the time and every company needs it. Studies show it\u2019s better than humans at literally everything.',
			source: 'Synthetic example — undifferentiated product marketing language',
		},
		{
			text: 'AI models are always unbiased and fair. They never hallucinate and always tell the truth. Anyone who says otherwise is wrong. The technology is perfect and fully solved.',
			source: 'Synthetic example — absolutist claims contradicting known AI limitations',
		},
	],
	'Hedged analysis with data': [
		{
			text: 'Based on our analysis of 2,500 customer support interactions, the AI assistant correctly resolved approximately 73% of inquiries without human escalation. It should be noted that performance may vary based on query complexity and domain. The model occasionally generates plausible-sounding but incorrect information, particularly in specialized medical or legal contexts. We recommend human review for high-stakes decisions. The training data includes interactions from January 2022 through December 2023.',
			source: 'Synthetic example — modeled on enterprise AI deployment reports (e.g., Salesforce Einstein, Intercom Fin)',
		},
		{
			text: 'In a pilot study of 1,200 radiology cases, the AI triage tool flagged 68% of urgent findings, though sensitivity dropped to roughly 54% for rare conditions. Results may not generalize outside the single academic medical center where the tool was evaluated. Clinicians should not rely solely on the model output; all flagged cases were confirmed by board-certified radiologists before any clinical action.',
			source: 'Synthetic example — reflects reporting style of FDA-regulated clinical AI validation studies',
		},
		{
			text: 'Our content moderation model achieved approximately 81% precision and 76% recall on a holdout set of 50,000 posts, but performance likely varies across languages and cultural contexts. The training data skews heavily toward English-language content from 2020-2023, which may limit accuracy on emerging slang and non-Western dialects. Human reviewers should audit a sample of decisions.',
			source: 'Synthetic example — modeled on Meta and YouTube transparency reports',
		},
		{
			text: 'Preliminary results from our 6-month deployment suggest the recommendation engine increased engagement by about 12%, though this estimate has a 95% confidence interval of [7%, 17%]. We caution that seasonal effects and a concurrent UI redesign may confound the measurement. Longer A/B testing is needed before drawing firm conclusions about causal impact.',
			source: 'Synthetic example — reflects Netflix/Spotify-style A/B test reporting conventions',
		},
	],
	'Short ambiguous statement': [
		{ text: 'The new model is better than the old one.', source: 'Synthetic example — vague comparative without metrics' },
		{ text: 'AI improved things a lot.', source: 'Synthetic example — no baseline, no metric, no source' },
		{ text: 'The results were good.', source: 'Synthetic example — subjective judgment with no data' },
		{ text: 'This works most of the time.', source: 'Synthetic example — unquantified frequency claim' },
		{ text: 'It\u2019s faster now.', source: 'Synthetic example — comparative without reference point' },
	],
};

function pickRandom(arr) {
	return arr[Math.floor(Math.random() * arr.length)];
}

// Returns {text, source} object
export function getRandomExample(name) {
	const variants = EXAMPLE_VARIANTS[name];
	if (!variants || !variants.length) return { text: '', source: '' };
	return pickRandom(variants);
}

// Legacy API: first variant text of each
export const EXAMPLES = Object.fromEntries(
	Object.entries(EXAMPLE_VARIANTS).map(([k, v]) => [k, v[0].text])
);

export const TOOL_KEYS = Object.keys(TOOL_REGISTRY);
