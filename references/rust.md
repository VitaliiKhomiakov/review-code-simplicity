# Rust

Read `Cargo.toml` first: `edition` changes how long temporaries live, `rust-version` limits the available methods.

## Line length and layout

- The limit is `max_width` in `rustfmt.toml`, 100 by default.
- rustfmt owns the layout: it joins calls and chains that fit into about 60 columns, even after a trailing comma. Propose a break only where rustfmt would make it; otherwise shorten the statement with named variables.
- rustfmt leaves a chain untouched, without a warning, when it contains a string that does not fit into the limit. Formatted code can still have long lines.

## Looks redundant, is not

- `let cached = map.lock().unwrap().get(k).copied();` before a `match`. With the lock inside the `match` expression, the guard lives until the end of `match`, and a second `lock()` in an arm deadlocks. `if let … else` does the same before edition 2024.
- `let _guard = …`: `let _ = …` drops the value immediately.
- An inner block or `drop(guard)` that ends a lock or a borrow early.
- `unwrap_or_else(f)` and `ok_or_else(f)`: the forms without `_else` always evaluate their argument.
- `checked_*` and `saturating_*`: plain arithmetic panics on overflow in debug builds and wraps in release builds.
- `.clone()` that ends a borrow or moves a value into a thread or task.

## Usually redundant

- `is_some()` followed by `unwrap()`: use `if let` or `let … else`.
- A clone or `collect()` whose result is only borrowed or iterated once.
- A trait with one implementation, or `Box<dyn Trait>` built where it is used.
- `Arc<Mutex<_>>` that never leaves one thread.

`.ok()`, `unwrap_or_default()`, and `let _ = result` can hide an error. Treat them as hidden failures, not as style.

## Standard replacements by version

`let … else` 1.65; `Option::is_some_and`, `OnceLock` 1.70; `LazyLock` 1.80; `Option::is_none_or` 1.82; `if let … && …` 1.88 with edition 2024.

## In use without visible callers

`pub` items of a library crate; code behind `cfg(feature = "…")` or `cfg(target_os = "…")`; trait implementations reached through generics or derive; macros; `build.rs`; `#[no_mangle]` exports; `tests/`, `benches/`, and `examples/`.
