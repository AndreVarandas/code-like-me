# A private, portable Markdown profile

For automatic setup split the example below across the shared index and scoped files as described in SKILL.md. For a standalone export use one file. Create new private directories with mode 700 and files with mode 600 on Unix. Keep existing preferences on refresh, show conflicting changes before replacing confirmed choices, and omit empty sections.

Use this shape, replacing the fictional example with real observations. Use anonymous project labels and short commit IDs for private provenance. Avoid raw source, paths, emails, credentials and product names. Illustrate consequential choices with tiny rewritten examples using neutral names.

```md
# My coding preferences

## Shared
- [confirmed] Name boolean helpers as questions, e.g. canRetry().

## PHP
- [recurring, A 123abcd and B 456def0] For an optional lookup, return null
  when absent. For a required resource, use the existing exception path.

### Laravel
- [confirmed] Keep single-use validation in the controller unless the
  authorization decision needs the same input.
```

A recurring rule needs independent examples across projects. Count repeated copies of one template once. Shared rules need evidence across languages or explicit confirmation. With one project, keep observations scoped to that project unless confirmed. Put uncertain or conflicting observations in the conversation, outside the active rules. Include exceptions and triggers that would actually change a future diff. A developer's explicit correction wins over frequency.
