# Go

Read `go.mod` first: the `go` directive decides loop-variable semantics and which standard functions exist.

## Line length and layout

- gofmt has no line limit. It neither wraps nor joins lines, so a manual break stays.
- golangci-lint `lll` defaults to 120 but counts a tab as one column (`tab-width: 1`), so it accepts indented lines that cross the guide in the editor.
- A wrapped line must end with an opening bracket, `,`, `.`, or a binary operator. A line that starts with `&&` or `.Method()` does not compile. One argument per line needs a comma after the last argument.

## Looks redundant, is not

- `if m == nil { m = map[K]V{} }` before a write: writing to a nil map panics.
- `[]T{}` instead of a nil slice when the value reaches `encoding/json`: nil becomes `null`, empty becomes `[]`.
- `if err != nil { return err }` followed by `return nil` when `err` has a concrete pointer type. Returned directly, a nil pointer becomes a non-nil `error`.
- `x := x` for a closure or goroutine when `go.mod` says `go 1.21` or lower.
- `defer` in its own function: in an extracted helper it runs when the helper returns, so a lock or file is released earlier.
- `%w`: with `%v`, `errors.Is` and `errors.As` stop working for callers.
- A small interface declared by its consumer and implemented by a test double or another package.

## Usually redundant

- A nil or length check before `range`, `len`, `append`, `delete`, or a map read: all of them accept nil.
- A loop that only appends: `append(dst, src...)`.
- `x := x` in a loop with `go 1.22` or later.
- An interface with one implementation and no test double, or a factory for a struct that needs no setup.

## Standard replacements by version

`strings.Cut` 1.18; `errors.Join` 1.20; `min`, `max`, `clear`, `slices.Contains` 1.21; `cmp.Or`, `for i := range n` 1.22; `maps.Keys`, `slices.Collect` 1.23.

## In use without visible callers

Exported names of a library module; methods that satisfy an interface; fields and methods read by `encoding/json` or templates; `init`, blank imports, build tags, `//go:embed`, `//go:generate`, `//go:linkname`, cgo `//export`.
