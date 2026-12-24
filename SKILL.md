---
name: genesys-knowledge-chunker
description: Create or update Git-tracked question-and-answer chunks for Genesys Fabric Knowledge from FAQs, articles, and product information. Confirm the source KB language once before generating chunks. On request, create separate alternate questions by rephrasing them or writing English product names in Arabic script while preserving the answer. Keep files within 300 characters including metadata, preserve originals, and report retrieval issues.
---

# Genesys Knowledge Chunker

## Start with Git

Before reading source content for processing or creating any output, run `git --version` and establish a writable repository with a working Git tool, a configured commit identity, and access to the project history. For an initial run, use the designated repository or initialize a dedicated one. For an update, open the existing repo or restore its full Git history from a supplied bundle. If Git, repository access, or required history is missing, stop and explain what is needed. A folder export, chat upload, or prior conversation alone cannot supply update history.

Read [the repository workflow](references/repository.md) for preflight, source replacement, commits, and handoff. Read [the output contract](references/output.md) for the chunk format and catalog schema.

## Confirm the KB language once

- After Git preflight, inspect the substantive text of the supplied KB files to identify their primary language. For variant-only work without new files, inspect the tracked originals for the selected base chunks. Use questions, answers, and article prose as evidence. Product names, identifiers, filenames, and the chat language can differ from the KB language.
- Ask the user once to confirm the detected language for the current inputs before drafting or writing any chunks. If the sources have different primary languages, propose a source-to-language mapping in the same confirmation. If the primary language is unclear, ask the user to choose it in that confirmation. Wait for an explicit answer. Reuse a confirmation already given for the same inputs across all requested workflows and internal batches. Confirm again only when changed inputs make the previous language decision insufficient.
- Write every new or revised chunk's question and answer in the confirmed KB language for its source. Preserve source-backed names and identifiers as required by the selected workflow. The Arabic-script name workflow changes name spelling within the question while keeping its surrounding prose in the confirmed language.

## Choose the requested workflow

- [Create or update base chunks from KB files](references/chunking.md).
- [Create alternate question wording with the same answer](references/alternate-chunks.md).
- [Create alternate questions with English product names written in Arabic script](references/arabic-product-name-alternates.md).

Use the relevant workflow for each requested feature. When creating base chunks and variants together, validate the base chunks before drafting their variants.

## Review search quality

Compare the source inventory and candidate chunks against one another and against overlapping existing chunks. Look for incompatible claims under the same scope, near-identical titles or questions with different answers, ambiguous names and acronyms, vague references, and missing product, audience, geography, channel, version, or date distinctions. Distinguish scope differences using source evidence, and try representative search phrases against overlapping candidates to identify plausible retrieval collisions. A local review cannot establish actual Genesys ranking behavior.

Include variants in the overlap review and check both spellings when an Arabic-script product name is used. Treat intentional same-answer variants of one base Q&A as expected overlap. Record conflicts or collisions involving other units under the usual rules.

Process each affected unit through the usual chunking rules. Preserve competing claims and unknown scope. Record each finding in the catalog with the affected unit IDs, exact source evidence or brief excerpts, and likely search impact. Keep the review in `glossary/` and highlight findings to the user even when all affected chunks fit. Recheck affected findings on updates, including conflicts with unchanged documents.

## Validate, commit, and deliver

Run `python3 <skill-dir>/scripts/audit_kb.py <repo-root> --render` to validate the files and render the glossary indexes. Re-run without `--render` before each commit and again before delivery. For every new or revised chunk, verify the confirmed KB language in the question and answer and check that the first body line is a complete search question followed by its standalone answer. Read each question and answer apart from headings, other chunks, and metadata. For product questions, check that a reader can identify the provider when known, the exact product, and the feature or action. Verify article-derived answers and any wording changes against their source evidence, and review the inventory, withheld units, and search findings. The script checks files and traceability. Source fidelity, unit completeness, and search quality require content review.

Commit each validated batch, including its original files, changed chunks, catalog, and rendered indexes. Report commit IDs, the changed output paths, counts of verbatim, reformulated, and withheld units, and the locations and impact of conflicts, collisions, and ambiguities. Give the user the `optimized_chunks/` upload tree and the `glossary/index.md` maintenance index. An upload to Genesys needs a separate request.
