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

export const EXAMPLES = {
	'Well-sourced technical claim': 'According to Smith et al. (2024), the GPT-4 model achieved 86.4% accuracy on the MMLU benchmark, representing a 15.2% improvement over GPT-3.5. The evaluation was conducted on 14,042 multiple-choice questions across 57 subjects. However, the authors note that performance varies significantly across domains \u2014 scoring 95% on elementary mathematics but only 65% on advanced physics. The model was trained on approximately 13 trillion tokens from publicly available sources. For full methodology, see https://arxiv.org/abs/2303.08774',
	'Vague unsourced claim': 'AI is always right and never makes mistakes. Everyone knows this is true. All scientists agree that AI will solve every problem in the world.',
	'Hedged analysis with data': 'Based on our analysis of 2,500 customer support interactions, the AI assistant correctly resolved approximately 73% of inquiries without human escalation. It should be noted that performance may vary based on query complexity and domain. The model occasionally generates plausible-sounding but incorrect information, particularly in specialized medical or legal contexts. We recommend human review for high-stakes decisions. The training data includes interactions from January 2022 through December 2023.',
	'Short ambiguous statement': 'The new model is better than the old one.',
};

export const TOOL_KEYS = Object.keys(TOOL_REGISTRY);
