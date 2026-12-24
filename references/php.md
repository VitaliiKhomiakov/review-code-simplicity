# PHP

Read `composer.json` first: the `php` constraint decides which functions and deprecations apply.

## Line length and layout

- PHP CS Fixer has no line-length rule. PHP_CodeSniffer has `Generic.Files.LineLength`; its PSR-2 and PSR-12 standards warn above 120 characters.
- `single_line_throw` in the PHP CS Fixer set `@Symfony` (not in `@PSR12` or `@PER-CS`) forces an exception into one line. Report the conflict with this rule; building the message in a variable first often makes the line fit without touching the configuration.
- `method_argument_space`: `@PSR12` and `@PER-CS` put every argument on its own line as soon as one is; `@Symfony` keeps the list as written.

## Looks redundant, is not

- `null === $key ||` before `isset(self::MAP[$key])`: see the counterexample in `SKILL.md`.
- `array_values()` after `array_filter()`: the filter keeps the keys, and with gaps `json_encode()` returns an object instead of a list.
- An explicit callback in `array_filter()`: without it `'0'`, `0`, and `''` are dropped.
- `'' === $value` instead of `empty($value)`: `empty('0')` is true.
- `true` as the third argument of `in_array()`: without it `in_array('1e1', ['10'])` is true.
- `array_key_exists()` instead of `isset()`: `isset()` is false for a key whose value is `null`.
- A parameter name: named arguments make it part of the public contract.

## Usually redundant

- `is_array()` before a strict comparison of `json_decode(…, true)['key'] ?? null` with a string: see the example in `SKILL.md`.
- For maps with string keys, `array_keys(array_intersect_key($a, $b))` followed by `array_flip()`: keep the result of `array_intersect_key()` and use `array_diff_key()` directly. If the keys are used elsewhere, check those consumers too.

`??` also silences an undefined key or property, so a typo looks like missing data. Treat a doubtful `??` as a hidden failure.

## In use without visible callers

Symfony autowiring, autoconfiguration, and service tags; attributes such as `#[Route]`, `#[AsMessageHandler]`, `#[AsCommand]`, `#[AsEventListener]`; YAML and PHP configuration; Twig templates; Doctrine hydration and lifecycle callbacks; serializer getters; `__call`; class names in strings.
