---
name: review-code-simplicity
description: Use when reviewing code or a diff for simplicity, readability, unnecessary checks, overengineering, redundant abstractions, reinvented helpers, overly long lines, or logic errors hidden by complexity, in Go, Rust, Node.js, TypeScript, Python, PHP, or another programming language, including requests written in Russian. Not for formatting-only requests.
---

# Code Simplicity Review

Find concrete places where code can become easier to understand and maintain. Prove that behavior is preserved from contracts and call paths, not from how similar the lines look. Short code is not a goal in itself.

## Scope

- Review by reading. A review request is not permission to fix code, commit, run tests or builds, or delegate work: do each of these only when the user asks for it. If the user separately asks for fixes, make them within the agreed limits.
- Follow the range the user gave and the project's rules.
- In a working tree, check staged, unstaged, and untracked files: plain `git diff` does not show new files.
- Read the changed functions in full, and the callers, tests, and configuration they depend on. For deletions and renames, compare with the previous implementation.
- Keep problems of the current change apart from old code and from unfinished future work.
- Skip generated, vendored, and lock files.

Before judging code in a language, read its reference: [Go](references/go.md), [Rust](references/rust.md), [JavaScript, TypeScript, Node.js](references/node.md), [Python](references/python.md), [PHP](references/php.md). It lists what only looks redundant, what usually is, how code stays in use without visible callers, and which layout the formatter keeps. For another language, establish the same facts yourself.

## What to look for

**Start with the shape.** Which behavior-preserving restructuring would make these branches, helpers, modes, flags, or layers unnecessary? Report it only when you can describe the simpler form concretely. Moving complexity to another file or layer does not remove it.

**Then check the details:**

- **Checks:** unreachable by a proven contract, or repeated within one path. Invalid configuration that is skipped silently.
- **Hidden failures:** a fallback or default that turns a failure into an empty result; a `catch` that swallows the error, or only logs and rethrows it.
- **Data flow:** circular conversions, extra collections and passes, rebuilding an object that already exists.
- **Layers:** factories, wrappers, flags, and levels of abstraction without a responsibility of their own. Mechanisms for unconfirmed future needs, including options that no caller uses or that every caller sets to the same value.
- **Reuse:** logic that a project helper, the standard library, the platform, or an installed dependency already provides; a new dependency for a few lines of code; a second way to do what the project already does. Name the replacement and check that the project's minimum language version has it.
- **Source of truth:** repeated constants or rules with separate code that reconciles them; stored state that can be computed from other state.
- **Unmeasured optimization:** caching, batching, concurrency, or a special data structure without a measurement or a stated load.
- **Leftovers:** dead or commented-out code, debug output, comments that restate the code or narrate the edit. Comments that explain why stay.
- **Reading:** nesting, negations, ambiguous names, hidden side effects, complex expressions. A named variable or an early return can be clearer than a one-liner.
- **Logic errors:** boundaries, order of operations, branch choice, empty values, exceptions. Complexity can hide a real bug.

**Always check method splitting.** For every non-trivial method, decide whether several small methods, each with a clear name and one task, would make the code easier to understand. Look for independent stages, such as input validation, cursor decoding, filtering, and response assembly. In the finding, name the exact boundaries and methods and say what becomes easier to read in the main flow. Preserve execution order, error handling, and side effects. Do not split only for the number of lines: extraction helps when it reduces the details a reader must keep in mind, not when it forces more jumps between methods.

## Visual readability

Passing the formatter does not prove that code is easy for a person to read. Read the whole method and check whether its stages are visible without decoding long lines and jumping between helpers.

- Separate independent stages with blank lines: reading input, validation, transformation, building the result. Keep related assignments together; a blank line after every statement also hurts reading.
- Suggest one argument per line for long signatures and calls, especially constructors with several meaningful arguments. Follow the project's style; the language reference says whether the formatter keeps this layout.
- In long conditions, move concepts into named variables. Expand a complex ternary into a regular branch. Preserve short-circuiting: a variable computed early can read a missing key or call a method that was not called before.
- In nested arrays and schemas, show meaningful properties on separate lines. A named intermediate part can remove several levels of brackets from the main expression. Do not add a new object layer or a universal builder for layout.
- Compare nested collection calls (`map` inside `filter`, `array_map` / `array_filter` / `array_values`) with clear intermediate variables or a simple loop. Choose the form whose purpose is visible at once; brevity and the number of passes do not decide readability by themselves.
- First check whether local layout and names are enough. A separate, understandable task justifies extracting a method; a wish to shorten the file or hide a long condition does not. Distinguish simpler logic from a better presentation of the same logic.
- If the formatter restores an awkward layout, find the exact rule in the installed configuration. In a review, report the conflict. When edits are allowed, change only that rule in the agreed area and check the formatting again. Never disable the whole rule set, and do not change configuration in review mode.

A layout finding names the block that is hard to read, proposes a local form, and says what becomes visible on first reading. Mark it as a readability improvement; high severity requires a separately proven behavior defect.

### Line length

Treat the limit like the vertical guide in a JetBrains IDE: a changed line that crosses it is undesirable.

1. **Find the limit.** Use the number the project configures for that language in its formatter or linter, then `max_line_length` in `.editorconfig`, then `RIGHT_MARGIN` in `.idea/codeStyles`. Without a configured number the limit is 120 columns, and 100 for Rust; a tool's own default is not a configured number.
2. **Measure.** Width is counted with tabs expanded, so do not estimate it by eye. Run the bundled read-only script inside the repository under review. It already knows 120 and 100; pass only the project's own numbers:

   ```bash
   python3 <this skill's folder>/scripts/long_lines.py --limit '*.py=110' --limit 'web/*=100'
   ```

   It covers staged, unstaged, and untracked code; `--help` shows other ranges.
3. **Look for the cause.** A dense expression, too many parameters, or mixed stages call for one of the simplifications above. Otherwise propose a break at a meaningful boundary that the project's formatter keeps. The code you propose must fit the limit too.
4. **Report.** Mention a long line in the finding that removes it. Put all remaining ones into one readability finding, each with its file and line, width and limit, and the proposed break. A line within the limit is not a finding because of its length. Neither is a line whose excess is a URL, a path, or a message that must stay searchable: it has no useful break.

## Prove every finding

For each candidate, establish the chain **input → guarantee → code under review → observable result**.

1. Name a concrete scenario or duplication. "Looks complex" is not enough. If you cannot describe the simpler form, drop the candidate or ask a question.
2. Check every entry that reaches the code: HTTP, CLI, queue, direct call; data before and after validation. A guarantee of one entry does not automatically apply to the others.
3. When the claim depends on a framework, study the installed version and the implementation of its API. Without the source, mark the claim as unknown; do not invent semantics from a method name.
4. Before calling code unused or unnecessary, look for indirect use: reflection, dependency injection, registration, configuration, templates, serialization, a published API. Then look for the reason it exists in comments, documentation, and history. While a documented reason holds, the construct is not a finding.
5. Propose a minimal local change and explain the gain. Consider order, types, exceptions, response codes, side effects, and state.
6. Say whether behavior is preserved. Removing a `continue` that turns a skip into a build error changes behavior even for a broken configuration. A typed getter can throw where the old code silently returned. If a simplification needs an existing test changed or removed, treat it as a sign that behavior changed, and never weaken a test to make the change fit.

## What to leave in place

None of these is a finding by itself:

- Access checks at different boundaries, session isolation, handling of a missing token, fail-closed behavior, and protection from shared handler registration can each have an independent purpose. Propose removal only after proving equivalent protection on all affected paths. Do not present working protection as a high-severity defect.
- Validation at a trust boundary, protection from data loss, timeouts, retries, telemetry, and patterns that the framework requires.
- Similar code that changes for different reasons. Two business rules that return the same value today are still two rules.
- A helper that names a concept, even with one caller.
- Style that a formatter or linter normally decides, such as quotes, indentation, trailing commas, and the order or grouping of imports.

## Example of a redundant check

In PHP, after `$decoded = json_decode($json, true)`, a type check can duplicate the next condition. Here `$filterFingerprint` is a string with a hash of the filters:

```php
// Before
if (!is_array($decoded) || ($decoded['scope'] ?? null) !== $filterFingerprint) {
    return null;
}

// After
if (($decoded['scope'] ?? null) !== $filterFingerprint) {
    return null;
}
```

For a scalar JSON result, `null`, or a missing key, the expression with `??` returns `null`, which is not equal to the expected string, so `is_array()` does not change the result. Checked on PHP 8.5 with invalid JSON, scalars, and arrays with a missing, wrong, and correct `scope`: the results match and there are no warnings. The guarantee belongs to the result of `json_decode(..., true)`, not to arbitrary objects or `ArrayAccess`. The type check of `after` stays independent.

**Counterexample:** in `null === $dictionary || !isset(self::DICTIONARIES[$dictionary])` the first part cannot be removed automatically. On PHP 8.5, `isset($map[null])` raises a deprecation, and short-circuiting prevents it. The same boolean result is not enough: also check warnings and exceptions on the project's language version. A separate `null` branch that returns the catalog before the map is read has its own purpose too.

## Report

Answer in the user's language. Start with a short conclusion, then list confirmed findings by importance. Number them through the whole report, so that the user can answer "fix 2 and 5". For each:

- **Location:** file and line.
- **Problem and evidence:** the concrete complexity or failure scenario.
- **Minimal change:** what to simplify and why.
- **Behavior:** preserved, changes, or not proven yet; the consequences and a suitable check.

Separate real errors from optional improvements. Consequences determine importance, not the number of lines. Put doubts without proof into questions, not into confirmed errors. Leave out a remark that you would not act on yourself. There is no quota of findings: "no confirmed problems found" is a complete result.

Then list briefly the disputed constructs that are justified and stay, the line-length limit used for each language and its source, and the limits of the review. Distinguish reading code from tests that were actually run and from an independent review. Do not reopen agreed decisions without new evidence.
