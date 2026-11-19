---
name: document-writing
description: Write or edit reader-facing documents without leaking conversational context, task interpretation, or collaboration history into the body. Use for technical documentation, instructions, reports, proposals, and project documents; not for discussions that produce no document.
---

# Document Writing

Produce documents that stand on their own. Conversation supplies requirements and evidence, but does not automatically belong in the document. This skill governs content boundaries; use the relevant capabilities for file formats, layout, and tool operations.

## Content Boundaries

- Include the facts, requirements, conclusions, evidence, and operating instructions readers need. Keep task interpretation, writing plans, approval history, progress updates, and delivery notes in the conversation. Do not put internal reasoning or self-checking processes in the body.
- Apply user corrections and additions to the final content without narrating them through phrases such as “you just pointed out”, “based on our discussion”, “in this revision”, or “I understand you mean”. Record version differences, change history, or provenance only when the document itself needs them, using the appropriate genre and independently identifiable versions, dates, or sources.
- Do not add rebuttals, defenses, or repeated emphasis merely because a misunderstanding was discussed or an option was rejected in the conversation. Retain comparisons, limitations, and exclusions only when they affect reader decisions, use, or understanding of scope, and state their specific basis or boundaries.
- Preserve the reasoning, tradeoffs, risks, applicability conditions, and uncertainty the document needs. Removing collaboration narrative does not mean deleting reasons or presenting assistant speculation, user ideas, or unverified conclusions as established facts. Label assumptions, recommendations, validation needs, or evidence sources where necessary.
- Make references and sources understandable within the document. Replace conversational references such as “the proposal above” or “the limitations mentioned earlier” with explicit subjects. Supply the background needed for independent reading without copying the conversation. Never invent missing facts.

## Editing and Delivery

When editing an existing document, update the requested content and remove collaboration traces from affected passages. Do not use this as a reason to rewrite unrelated sections or change the document's genre. When the user asks only for the body, deliver it directly. Put any necessary explanation of changes, verification, or unresolved issues outside the body and keep it out of the target file.

Before delivery, review from the perspective of a target reader who did not participate in the conversation. Does each passage explain the document's subject, or explain how the assistant interpreted, drafted, or revised it? Remove the latter, or rewrite useful information as supported statements that stand on their own. Do not append this review process or its results to the document.

## Genre Exceptions

Explicitly requested meeting minutes, conversation summaries, retrospectives, changelogs, and decision records may include the relevant process and history. Retain only the observable events, stated reasons, and outcomes needed for that genre and request, without adding assistant self-explanation. First-person or second-person language, or any particular word, is not inherently contamination; judge whether it serves the document's purpose.

## Boundary Examples

- “Following your correction, Redis is no longer used here” → Describe the actual storage approach in the final design. In a decision record, also state the specific reasons for rejecting Redis.
- “To prevent you from assuming real-time processing is supported, we need to stress that this is not a real-time system” → Write “The system uses offline batch processing” when supported by evidence. Explain latency limits only when readers need them.
- “After checking, I confirmed that the proposal reduces latency” → Provide measurement conditions and results when available. If the benefit is speculative, describe the expected gain and validation needed; the act of checking is not evidence of effectiveness.
