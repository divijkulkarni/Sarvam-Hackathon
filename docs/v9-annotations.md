# Bilingual annotation and data protocol

Use [the blank template](v9-template.json) for private work. It intentionally fails until the missing fields are completed. [The demonstration](v9-development.json) contains authored material only. Keep recordings, reviewer notes, manifests and exports outside the repository. Keep any real identity mapping separately.

## Blind review

1. Assign the partition before scoring. Keep speakers, sessions, prompts, translations and paraphrases together. Check the collection against earlier batches and both shipped fixture files. Freeze version, rights and eligibility. Withhold unseen data from policy authors until the policy is fixed.
2. An authorized bilingual listener writes the reference from the audio without seeing predictions. A second listener independently checks the words, language switches and uncertainty. Preserve pauses or hesitations under one declared convention. Never edit a reference to fit a prediction. Record inaudible content and reference disputes in notes. Withhold disputed targets.
3. Freeze the prediction verbatim. A bilingual reviewer compares it with the checked reference without viewing the engine report. Keep separate private copies for independent reviewers. Record a pseudonymous reviewer token, confidence, relationship, category and exhaustive expected flag kinds where feasible.
4. A different adjudicator reviews disagreements against the recording. Retain both prior versions and the rationale privately. Use review for unresolved cases. Change the version on every amendment. Report disagreement and exclusions. Do not recycle examined examples into a fresh independent claim.

## Judgment examples / निर्णय के उदाहरण

| English | हिन्दी |
|---|---|
| Count a wrong word, extra word or omission as different. First check the reference against audio. | गलत, अतिरिक्त या छूटे शब्द को अलग मानें। पहले रिकॉर्डिंग से मूल पाठ मिलाएँ। |
| Accept harmless spelling or Unicode differences only when the spoken word is the same. | केवल लिखावट या यूनिकोड का अंतर हो और बोला गया शब्द वही हो तो समतुल्य मानें। |
| Compare switched languages span by span. Keep an English loanword in context. A Roman spelling may have several readings. Mark review when audio or meaning is ambiguous. | भाषा बदलने पर हर अंश अलग जाँचें। उधार लिए अंग्रेज़ी शब्द का संदर्भ देखें। रोमन वर्तनी के कई उच्चारण संभव हैं। संदेह हो तो समीक्षा चुनें। |
| Check which action each negation governs. A prohibition can differ from a statement. | हर नकार किस क्रिया पर लागू है, देखें। “मत” और “नहीं” का आशय अलग हो सकता है। |
| Read the sign, decimal, grouping, currency, recipient and exact unit aloud. Check dates and IDs digit by digit. | चिह्न, दशमलव, अंक समूह, मुद्रा, प्राप्तकर्ता और इकाई जाँचें। तारीख और पहचान संख्या का हर अंक मिलाएँ। |
| Distinguish a wrong transcription from a wrong evaluation. Keep the lexical edit even if humans accept the wording. | प्रतिलेखन और मूल्यांकन की गलती अलग रखें। मानव स्वीकृति मिलने पर भी शाब्दिक अंतर दर्ज रखें। |

## Schema 2

UTF-8 JSON object with schema 2, version (ASCII token, 1–64 characters) and cases. Use a unique id of 1–64 ASCII letters, digits, underscores or hyphens. Import 1–100 cases with at most 20,000 combined reference and hypothesis code points per batch. Both strings are limited to 500 each. A nonblank reference is required. Empty hypothesis means no words recognized. Unknown keys and malformed strings fail validation.

| Fields | Meaning |
|---|---|
| language, script, codeSwitching | Configured language from /api/config, nonblank script description and boolean. Use unknown when no language is justified. |
| source, provenance, rights | Non-sensitive origin label, synthetic / external / recording and pending / authored / licensed / consented. Recordings require consent. Authored rights apply only to synthetic material. Keep proof separately. Never import content you lack permission to process. |
| category, partition | Error family and exactly one of development, regression, independent, human-adjudicated or real-speech. Synthetic data stays in the first two. Real speech requires recording provenance. A real-speech row can also have adjudicated annotation status. |
| annotation | pending has no labels or reviewers. authored belongs to development or regression. reviewed needs reviewer and confidence (low, medium or high). adjudicated additionally needs a distinct adjudicator. Human-adjudicated partition permits only pending or adjudicated records. |
| relationship | equivalent for the same spoken content, different for a genuine error, review when ambiguous, null while pending. |
| expectedCritical | null means unaudited. An empty array means an exhaustive check found no flags. Otherwise supply up to 20 unique expected kinds, including all expected review warnings. Use the exact backend kind strings. |
| notes | Up to 500 characters of private rationale. Keep secrets and personal data out. |

Example flag kinds include negation, command or scope, number, amount, missing amount, unexpected amount, currency, amount order, amount association, numeric expression, quantity, time, date, identifier, phone, marked phrase or unit and potential semantic change. A detected cue prompts review. It does not certify clinical harm.

The checker rejects duplicate IDs or normalized ordered pairs. Across partitions and within evaluation partitions it checks reference overlap and reversed pairs, including normalized Levenshtein similarity of at least 0.90 for strings of at least ten characters on both sides. It also checks evaluation cases against both shipped sets. Normalization can conservatively flag unrelated cases. Short nonidentical strings, paraphrases, shared recordings and split batches require external review. There is no global dataset registry. A schema check cannot establish rights or reviewer independence.

## Import and export

Open Datasets → Evaluator validation and annotations. Import the completed file, inspect records and use Export annotations with transcripts for a private round trip. Edit a new private copy to add judgments. Evaluate only after freezing labels. Export study JSON for aggregate review. It omits raw transcripts, reviewer identifiers and notes but contains IDs, source, labels, metadata and offsets. Keep exports local. No history entry or provider request is made.
