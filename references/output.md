# Output contract

```text
original_docs/
  Card FAQ.pdf
optimized_chunks/
  cards/
    atm/
      daily_withdrawal_limit.md
      alternates/
        daily_withdrawal_limit/
          how_much_can_i_withdraw.md
          maximum_per_day.md
glossary/
  catalog.json
  index.md
  cards/
    index.md
    atm/
      index.md
      alternates/
        index.md
        daily_withdrawal_limit/
          index.md
```

`original_docs/` contains only exact byte copies of the supplied source files. Preserve source filenames and any useful provided directory hierarchy. If filenames collide, place the copies in distinct source directories. For an explicitly supplied replacement with a different filename, retain the supplied filename and preserve its identity through the catalog and Git history.

`optimized_chunks/` contains only upload chunks, with at least one topic directory per file. The default file format is standalone UTF-8 Markdown with LF line endings, no byte-order mark, and a blank line between metadata and body. Write plain metadata lines using `Product`, `Service`, or `Topic`, with optional `Scope`. Every used key has a non-empty value and appears once. Use at least one of the three main keys. Start the body of each new or revised chunk with one question on its own line and place the complete answer on the following line or lines. Existing Q&A labels may be retained. The entire saved file must fit, including any newline added by the writer.

```text
Product: Example Card
Topic: ATM withdrawals

What is the Example Card daily ATM withdrawal limit?
The Example Card daily ATM withdrawal limit is 500 USD.
```

`glossary/catalog.json` is the editable provenance and review list. Run the validator with `--render` after editing it. The root `index.md` links each source to all its units, reports withheld units and search findings, and links the mirrored indexes. The mirror follows `optimized_chunks/` and gives each directory its own `index.md`, with links to the chunks, source locations, and any child directories. Edit the catalog to change the rendered indexes.

## Convert articles into Q&A

- Apply this workflow to any material without an existing question and answer, including product summaries, reference tables, feature lists, and general information. If a source mixes formats, keep existing Q&A pairs together and convert the other material by section or record. Write questions users would naturally ask in the confirmed KB language.
- Use one Q&A per independently answerable search intent. An article may become several chunks when it addresses different questions. Keep each answer complete for its question, including any shared prerequisites, limits, exceptions, and qualifying details. Keep related facts together when separating them would make an answer misleading or incomplete. Apply the 300-character limit to each chunk and report any faithful Q&A that cannot fit as withheld.
- Write the answer from the original text. Use its wording where possible and keep any uncertain scope uncertain. Use the generated question as the catalog title and mark each conversion `reformulated`. Cite the exact source passage for each pair. For several pairs from the same passage, add a distinct topic or intent to each locator. In the note, describe the conversion and any wording changes.
- For example, an article that gives a daily ATM withdrawal limit for Example Card and separately explains where to check it can become one Q&A headed “What is the Example Card daily ATM withdrawal limit?” and a second headed “Where can I check the Example Card daily ATM withdrawal limit?” Use the amount for the first answer and the source's channel for the second.

## Make the subject explicit

- Build product questions from the source hierarchy: provider or brand, exact product or variant, then the feature, rule, or action the user is asking about. Arrange these in natural question order. For example, under a provider and product heading, “What is the interest rate?” becomes “What is the interest rate for Example Bank’s Platinum Credit Card?” If the source gives a separate cash advance rate, ask “What is the cash advance interest rate for Example Bank’s Platinum Credit Card?” Use only distinctions supported by the source.
- Apply the same check to supplied questions, generated questions, and alternate phrasings. Put the relevant names in the question itself even when they appear in metadata. Include conditions such as channel, location, transaction type, effective date, or customer segment when they change the answer. Use the scope provided by the source when a hierarchy level is missing, and record an ambiguity if the missing information leaves the product or answer unclear.

- Read the verified source heading, neighboring text, definitions, and the complete Q&A to identify what each reference means. Check pronouns (`it`, `they`, `its`), stand-ins (`this`, `that`, `those`), generic noun phrases (`the service`, `the card`), and implied subjects in the original language. If the name is established, use its source spelling and grammatical form. For alternate questions requested with Arabic-script names, follow the [Arabic-script product-name workflow](arabic-product-name-alternates.md). Keep distinct products, actions, people, and limits distinct, especially in comparative articles and instructions.
- Edit the whole referring phrase as needed. Keep articles and conjunctions that serve a grammatical function. For example, under an `Example Card` heading, “Can I renew it online?” becomes “Can I renew the Example Card online?” An answer such as “Yes, it can be renewed in the app.” becomes “Yes, the Example Card can be renewed in the app.” In “The guide says that the Example Card can be renewed online,” `that` introduces a clause and the product is already explicit. Keep the rest of the original wording unless a size edit is required.
- Read each part without its heading, metadata, or neighboring chunks. Name the entity wherever its identity would otherwise be unclear. A clear reference within that part can remain when repetition would add no retrieval value. Use a shorter source-attested name when it uniquely identifies the same entity. Never guess. If, for example, an answer says “It expires in 30 days” after mentioning both a voucher and a card, preserve that unresolved reference and record an `ambiguity` finding with both possibilities. Process the unit under the usual size and fidelity rules.

## Question variants

- Within the base chunk's topic directory, put new variants under `alternates/<base_chunk_stem>/`. The base stem is the original chunk's filename without `.md`. Use stable, distinct filenames and unit IDs based on the alternate wording. Find existing variants by their catalog entries, including entries created before the folder convention. Reuse them when rerunning the same request. Add further variants when the user asks for more. Move older variants into the new layout when the user requests reorganization, keeping their unit IDs and updating the chunk paths in the catalog.
- Add a `reformulated` entry under the base unit's source in the catalog. Use the alternate question as the title. Use the base source locator with a unique suffix such as `(question variant 1)`. In the note, identify the base unit by ID, describe the question change, and say that the answer was copied exactly. For Arabic-script name variants, include the original and Arabic-script spellings. The suffixed locator points to the same original Q&A.
- For example, a variant of `card_faq_daily_atm_limit` might use the ID `card_faq_daily_atm_limit_how_much`, the path `optimized_chunks/cards/atm/alternates/daily_withdrawal_limit/how_much_can_i_withdraw.md`, and the locator `Page 2, ATM withdrawals, question 3 (question variant 1)`. A suitable note is “Rephrased the question from card_faq_daily_atm_limit and copied its answer exactly.”

```text
Product: Example Card
Topic: ATM withdrawals

How much can I withdraw from ATMs each day with the Example Card?
The Example Card daily ATM withdrawal limit is 500 USD.
```

## Catalog fields

- `sources` is a list. Each source has a repository-relative `path` under `original_docs/`, a lowercase hex `sha256` calculated from the incoming original bytes, and a nonempty `units` list.
- Each unit has a stable, globally unique snake_case `id`, a `title`, and a precise `locator` in its source. Add the page, heading, question number, spreadsheet row or cell range, or line span as needed. Make locations distinct within each source. Retain an ID across revisions when the underlying unit is still the same.
- An emitted unit has a `chunk` path and `mode` set to `verbatim` or `reformulated`. Use `reformulated` for [article-to-Q&A conversion](#convert-articles-into-qa), reference substitutions, condensation, translation into the confirmed KB language, or [requested question variants](#question-variants). For reference substitutions, identify the original referring phrase, the replacement, and the source evidence for the name in `note`. Describe any additional condensation and how it preserves meaning. A withheld unit has `mode` set to `withheld` and a `note` explaining the specific blocker. When none of a file can be read, use a withheld entry with a location such as `Entire document` and explain the extraction failure.
- `findings` is a list, empty when the comparison finds no issues. Each finding has a `kind` of `conflict`, `collision`, or `ambiguity`, a list of affected unit IDs in `units`, and a `detail` describing the evidence, scope, and likely retrieval impact. Use at least two IDs for a conflict or collision. Cite the exact values or wording producing the issue, identifying which item each comes from.

```json
{
  "sources": [
    {
      "path": "original_docs/Card FAQ.pdf",
      "sha256": "replace this with the SHA-256 of the supplied original",
      "units": [
        {
          "id": "card_faq_daily_atm_limit",
          "title": "Daily withdrawal limit",
          "locator": "Page 2, ATM withdrawals, question 3",
          "chunk": "optimized_chunks/cards/atm/daily_withdrawal_limit.md",
          "mode": "reformulated",
          "note": "Qualified ‘the daily ATM withdrawal limit’ as ‘the Example Card daily ATM withdrawal limit’ in the question and answer, based on the Example Card section heading."
        },
        {
          "id": "card_faq_fee_schedule",
          "title": "International fee schedule",
          "locator": "Page 4, International fee schedule",
          "mode": "withheld",
          "note": "The regional fee tiers and their exceptions cannot all fit with metadata in 300 characters."
        }
      ]
    }
  ],
  "findings": []
}
```
