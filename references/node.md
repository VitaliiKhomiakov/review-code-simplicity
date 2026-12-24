# JavaScript, TypeScript, Node.js

Read `package.json` first: `engines` decides which built-ins exist on the server. For browser code the build target decides.

## Line length and layout

- The limit is Prettier `printWidth` or Biome `lineWidth`, then ESLint `max-len` (now `@stylistic/max-len`; the core rule is deprecated). Prettier also reads `max_line_length` from `.editorconfig`.
- `printWidth` is a target, not a maximum: Prettier leaves long strings and comments as they are.
- Prettier and Biome join arguments that fit on one line, so one argument per line does not survive there. They keep an object expanded when its first key starts on a new line.

## Looks redundant, is not

- `await` in `return await promise` inside `try`: without it a rejection bypasses `catch`, and `finally` runs before the promise settles.
- `??` instead of `||`: `||` also replaces `0`, `''`, and `false`.
- A runtime check behind a TypeScript type. `as`, `JSON.parse`, and a typed `fetch` wrapper check nothing at run time. The check is redundant only when a runtime parser covers every path to it.
- `async` on a function without `await`: it turns a synchronous throw into a rejection.
- Sequential `await` in a loop: `Promise.all` starts everything at once and changes order, load, and partial failure.
- A copy before `.sort()` or `.reverse()`: both change the array in place.
- `null` handling next to a default parameter: the default applies only to `undefined`.
- An explicit predicate in `.filter()`: `.filter(Boolean)` also drops `0` and `''`.

## Usually redundant

- Boolean modes in one function whose callers each use a fixed combination: write one function per mode.
- A nested ternary over a union: a `Record<Union, …>` map lets the compiler find a missing member. A value outside the union then gives `undefined` instead of the last branch.
- Copying the accumulator with spread in `reduce`: use a loop.
- `new Promise(…)` around a call that already returns a promise.

## Built-in replacements by Node.js version

`crypto.randomUUID` 14.17; `structuredClone` 17; `util.parseArgs` 18.3; `toSorted`, `toReversed` 20; `Object.groupBy` 21 (its result has no prototype); `Array.fromAsync` 22.

## In use without visible callers

Package `exports`, `main`, and `bin`; file-based routes; decorators and dependency injection; dynamic `import()`; names used as strings; templates; `toJSON`; scripts in `package.json`.
