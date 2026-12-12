---
project: 'Editor'
version: 1
status: draft
created: 2026-03-11
context_type: greenfield
---

# Editor: product requirements

## Functional Requirements

- FR-001: User can type text. Priority: must-have
- FR-002: User can start a comment with `<!--`. Priority: must-have
- FR-003: User can undo a change. Priority: must-have
- FR-011: User can end a comment with `-->`. Priority: nice-to-have
- FR-004: User can zoom in. Priority: nice-to-have <!-- A real comment. -->

A code block that starts right after a list marker:

- ```markdown
  Some code.
  ```

- FR-005: User can copy text. Priority: must-have

A code block with tildes around one with backticks:

~~~markdown
- FR-090: An example, not a requirement. Priority: must-have
```
- FR-091: An example, not a requirement. Priority: must-have
```
~~~

A longer code block around a shorter one:

````markdown
```markdown
Some code.
```
- FR-093: An example, not a requirement. Priority: must-have
````

- FR-008: User can paste text. Priority: must-have

An indented code block:

1. Write a requirement like this:

   ```markdown
   - FR-094: An example, not a requirement. Priority: must-have
   ```

The next line starts with inline code, not with a code block:

```save()``` runs after every change.

- FR-009: User can save a file. Priority: must-have

Two priorities on one line:

- FR-006: User can hide every line with Priority: nice-to-have in it. Priority: must-have

A comment with a forgotten end. The end of the next comment does not close it:

<!-- Ideas from the first meeting

- FR-010: User can count words. Priority: must-have

<!-- End of the ideas. -->

A comment that is never closed, so it hides nothing:

<!-- Ideas for later

- FR-007: User can print a page. Priority: must-have

A code block that is never closed, so it runs to the end of the file:

```markdown
- FR-092: An example, not a requirement. Priority: must-have
