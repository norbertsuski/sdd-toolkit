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
- FR-004: User can zoom in. Priority: nice-to-have <!-- The only real comment in this file. -->

A code block that starts right after a list marker:

- ```markdown
  Some code.
  ```

- FR-005: User can copy text. Priority: must-have

A code block with tildes around one with backticks:

~~~markdown
```
- FR-091: An example, not a requirement. Priority: must-have
```
~~~

Two priorities on one line:

- FR-006: User can hide every line with Priority: nice-to-have in it. Priority: must-have

A comment that is never closed, so it hides nothing:

<!-- Ideas for later

- FR-007: User can print a page. Priority: must-have

A code block that is never closed, so it runs to the end of the file:

```markdown
- FR-092: An example, not a requirement. Priority: must-have
