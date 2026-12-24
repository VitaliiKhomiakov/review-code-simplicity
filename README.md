# Code Simplicity Review Skill

A code review skill for Claude Code and Codex. It finds redundant checks, overengineering, reinvented helpers, overlong lines, and bugs hidden by complexity, and asks for evidence behind every finding. It does not change your code unless you ask for fixes.

Languages: Go, Rust, JavaScript, TypeScript, Python, PHP.

## Install

Claude Code:

```bash
git clone https://github.com/VitaliiKhomiakov/review-code-simplicity.git ~/.claude/skills/review-code-simplicity
```

Codex:

```bash
git clone https://github.com/VitaliiKhomiakov/review-code-simplicity.git ~/.agents/skills/review-code-simplicity
```

## Use

In Claude Code:

```text
/review-code-simplicity review my uncommitted changes
```

In Codex:

```text
$review-code-simplicity review my uncommitted changes
```

The line-length check needs `git` and `python3`.
