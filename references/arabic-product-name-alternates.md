# Create alternates with Arabic-script product names

Use the [shared variant rules](alternate-chunks.md#shared-variant-rules) for the base chunk, answer, metadata, size, naming, and validation. When the user gives no count, create one variant per selected eligible base chunk.

1. Identify the English-spelled provider, brand, or product name in the base question and verify which entity it names against the source. Use the Arabic-script spelling supplied by the user or attested for that entity in the KB. Otherwise use a recognizable phonetic rendering if the identity stays clear. For example, `Google` can become `جوجل`, and `Netflix` can become `نتفلكس`. Keep distinct entities and product variants distinct.
2. Use the Arabic-script spelling in the new question. Keep the surrounding prose in the confirmed KB language and preserve the product qualifiers and search intent. Keep any model or plan identifier whose spelling is needed to identify the exact variant. A name spelling change alone is enough to make a distinct alternate in this workflow.
3. Use a stable ASCII filename and catalog ID that distinguish the variant, such as `arabic_name.md` and `netflix_activation_arabic_name`. In the catalog note, identify the base unit, record the English and Arabic-script spellings used, and state that the answer was copied exactly.
4. If a base has no eligible English-spelled name or an Arabic-script rendering cannot identify the same entity clearly, skip it and report the reason.
