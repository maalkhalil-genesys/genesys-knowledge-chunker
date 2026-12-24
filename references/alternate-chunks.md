# Create alternate chunks

## Shared variant rules

1. Identify the selected Q&A and its source entry in the committed catalog. Use the accepted question and answer from the tracked chunk or from the validated base chunk when variants are requested during initial processing. Keep the base chunk and source document intact.
2. Check the base answer against the confirmed KB language. If its prose uses a different language, report the mismatch and skip that base so the alternate can meet both the language and exact-answer requirements. Names and identifiers in another script can appear in otherwise matching prose.
3. Make each alternate question distinct from the base and any other variant, and use the confirmed KB language for its prose. Keep the source-backed provider, product or service, feature or action, question intent, and any conditions that change the answer. Read the new question with the existing answer to verify that the answer covers it in full.
4. Save one new chunk per variant under `alternates/<base_chunk_stem>/` in the base chunk's topic directory. Copy the base answer exactly, including its label and formatting. Carry over base metadata and shorten optional metadata if needed without losing scope. Apply the 300-character limit to the whole file and use the [variant catalog and naming rules](output.md#question-variants).
5. Review, validate, and commit through the shared workflow. Report the base chunk, the number of variants added, and reasons for any shortfall.

## Rephrase the question

For a request for alternate wording, create the requested number of natural, meaningfully different search questions. Keep provider, brand, and product names in their source spelling. Use the [Arabic-script product-name workflow](arabic-product-name-alternates.md) when the request calls for that spelling change.
