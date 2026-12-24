# PHP

Read `composer.json` first: the `php` constraint decides which functions and deprecations apply.

## Line length and layout

- PHP CS Fixer has no line-length rule. PHP_CodeSniffer has `Generic.Files.LineLength`; its PSR-2 and PSR-12 standards warn above 120 characters.
- `single_line_throw` in the PHP CS Fixer set `@Symfony` (not in `@PSR12` or `@PER-CS`) forces an exception into one line. Report the conflict with this rule; building the message in a variable first often makes the line fit without touching the configuration.
- `method_argument_space`: `@PSR12` and `@PER-CS` put every argument on its own line as soon as one is; `@Symfony` keeps the list as written.

## Looks redundant, is not

- `null === $key ||` before `isset(self::MAP[$key])`: see the example below.
- `array_values()` after `array_filter()`: the filter keeps the keys, and with gaps `json_encode()` returns an object instead of a list.
- An explicit callback in `array_filter()`: without it `'0'`, `0`, and `''` are dropped.
- `'' === $value` instead of `empty($value)`: `empty('0')` is true.
- `true` as the third argument of `in_array()`: without it `in_array('1e1', ['10'])` is true.
- `array_key_exists()` instead of `isset()`: `isset()` is false for a key whose value is `null`.
- A parameter name: named arguments make it part of the public contract.

## Usually redundant

- `is_array()` before a strict comparison of `json_decode(…, true)['key'] ?? null` with a string: see the example below.
- For maps with string keys, `array_keys(array_intersect_key($a, $b))` followed by `array_flip()`: keep the result of `array_intersect_key()` and use `array_diff_key()` directly. If the keys are used elsewhere, check those consumers too.

`??` also silences an undefined key or property, so a typo looks like missing data. Treat a doubtful `??` as a hidden failure.

## Example: one check can go, a similar one must stay

Here `$expected` is a string, such as a hash of the filters for which the cursor was issued:

```php
$cursor = json_decode($json, true);

// Before
if (!is_array($cursor) || ($cursor['filters'] ?? null) !== $expected) {
    return null;
}

// After
if (($cursor['filters'] ?? null) !== $expected) {
    return null;
}
```

For invalid JSON, a scalar, or a missing key, `??` returns `null`, which is never equal to a string, so `is_array()` does not change the result. Checked on PHP 8.5: the results match and there are no warnings. The guarantee covers the result of `json_decode(…, true)`, not arbitrary objects or `ArrayAccess`, and only the key that is compared: another value, such as `$cursor['after']`, still needs its own type check.

The next check looks just as redundant, because `isset()` returns false for the key `null` anyway:

```php
if (null === $code || !isset(self::LABELS[$code])) {
    throw new UnknownCode();
}
```

It must stay. On PHP 8.5, `isset(self::LABELS[null])` raises a deprecation, and the first part prevents it. A branch that handles `null` before the lookup in its own way, for example by returning the whole list, has its own purpose too.

## In use without visible callers

Symfony autowiring, autoconfiguration, and service tags; attributes such as `#[Route]`, `#[AsMessageHandler]`, `#[AsCommand]`, `#[AsEventListener]`; YAML and PHP configuration; Twig templates; Doctrine hydration and lifecycle callbacks; serializer getters; `__call`; class names in strings.
