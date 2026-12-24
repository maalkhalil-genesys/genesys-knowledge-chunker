# Repository workflow

## Preflight

- Use the target repository root for `original_docs/`, `optimized_chunks/`, and `glossary/`. Confirm the root, branch, working tree status including untracked changes, and author and committer identity (`git var GIT_AUTHOR_IDENT` and `git var GIT_COMMITTER_IDENT`). Resolve any change already present in the managed paths before starting. Keep unrelated work and staged entries out of the batch. Use a dedicated repo if the user supplied documents without designating an existing KB repo.
- On updates, begin from the previous committed catalog and history. If working in temporary storage, restore the existing branch from an accessible repository or full Git bundle. Make newly generated history available to the user at handoff. Without a repository that can be written, committed, and handed back, stop before processing the documents.
- Use copy operations that preserve file bytes. Verify the SHA-256 of the supplied file against its copy and use that value in the catalog. Keep originals free of transformations and use LF checkouts for generated text so a chunk's count stays the same across checkouts. Include any required root `.gitattributes` changes in the audited batch. Use rules such as these and verify the effective attributes when the repository already uses filters or aliases.

  ```gitattributes
  /original_docs/** -text -eol -filter -ident -working-tree-encoding
  /optimized_chunks/** text eol=lf -filter -ident -working-tree-encoding
  /glossary/** text eol=lf -filter -ident -working-tree-encoding
  ```

## Ingest or revise

- Take new files or replacements from outside `original_docs/`. The user supplies the revisions and the skill updates that directory. For a replacement, identify the existing source by its tracked path and catalog. Ask for the mapping only if several candidates remain plausible. When moving a source to match a new supplied filename, update the catalog path and retain the IDs of continuing units. Never change a tracked source using generated text or a user-edited working copy whose supplied original was never verified.
- Compare an incoming replacement with its prior committed contents, using extracted text for binary formats. Rebuild affected units, keep surviving paths stable, remove superseded chunks, and update their catalog entries and findings. Compare overlap with existing units outside the affected topic when product aliases or shared terminology make that necessary. A byte-identical resubmission giving the same outputs needs no commit.
- When the user requests converting previously published articles, derive the Q&A from the tracked original. Keep the existing unit ID and path when one pair covers the same intent. If an article covers multiple intents, trace replacement pairs back to the original passage and reconcile any affected variants and findings.
- When an update affects a base Q&A, review its cataloged question variants in the same batch. Retain the IDs and paths of variants that still fit the revised intent and scope. Update their source locators and copy the current base answer exactly. Remove superseded variants when their base is removed or withheld, or when the revised Q&A can no longer support them. Report removals with the batch.
- Split large jobs into independently valid batches, normally grouped by source or a coherent group of sources. Each batch must leave the repo consistent, including when units are withheld. Keep unprocessed inputs outside the managed trees until their batch is ready. Create the three output directories as needed. Git does not record empty directories, so include empty required directories explicitly in any requested export.

## Audit and commit

1. Render the indexes and run the validator in check mode. Review the projected Git diff, including deletions and renamed paths. Check immediately before staging that the branch and managed paths still match the expected baseline plus your edits. If they changed independently during work, reconcile against the latest committed state before proceeding.
2. Stage only the batch paths, including intentional removals. Inspect `git diff --cached` for the managed paths and use `git diff --cached --check` to spot unintended whitespace changes. Preserve any whitespace the source requires. Hash the staged Git blob bytes for each added or replaced original and compare them with the incoming SHA-256. Use `git cat-file blob ":<repo-relative-path>"` to read those bytes. Fix any filter or attributes issue before committing.
3. Commit with a message describing the source or group and operation. If there are unrelated staged changes, use a path-scoped commit with `git commit --only -m "…" -- <batch paths>` and confirm that the committed files match the verified working files. Verify the commit diff and live status, and compare the committed original blobs to the incoming hashes. If validation or committing fails, keep working from the known state and report any unresolved failure explicitly. Never report uncommitted work as complete.
4. Give the user the commit IDs and upload tree. If the repo exists only in temporary storage, produce and verify a full Git bundle containing the working branch and its history, alongside any requested chunk export. The next update starts from that history. Keep Git operations local unless the user explicitly asks to push.
