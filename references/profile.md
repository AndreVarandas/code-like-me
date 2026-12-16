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

## Combining preferences

Group observations by decision and scope. Merge equivalent rules and keep meaningful exceptions. For a conflict within the same scope, use this order:

1. Direct instructions and explicitly adopted guidelines. A current explicit correction supersedes the older choice.
2. Decisions the developer specifically confirmed during comparisons. Choosing a whole implementation does not confirm each detail.
3. The exact aspects the developer selected from admired examples. Respect stated priority per aspect.
4. Patterns repeated across independent projects. Count shared templates once.
5. Incidental or historical observations. Leave these in the preview as suggestions.

A single selected example is enough to propose a scoped preference. Label it selected, with an anonymous source label, until approved. Avoid generalizing one framework's idioms to other languages without evidence or direction. For a tie, show the competing choices and ask a concrete question. Keep unresolved choices out of active rules and retain any existing confirmed rule until explicitly changed. Never settle conflicts by line count or recency alone.

Example: A is selected for API documentation and B for application structure. A uses repository classes. Ignore that detail. If B keeps CRUD in controllers, propose direct controllers for routine operations. If the developer explicitly wants separate actions for payments, keep that exception. A preference for JSDoc about units and edge cases can coexist with both.
