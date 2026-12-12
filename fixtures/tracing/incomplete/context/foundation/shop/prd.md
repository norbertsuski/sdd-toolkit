---
project: 'Shop'
version: 1
status: draft
created: 2026-03-11
context_type: greenfield
---

# Shop: product requirements

## User Stories

### US-01: Find a product

- **Given** the product list
- **When** the user opens a category
- **Then** only its products are shown

### US-02: Compare two products

- **Given** two chosen products
- **When** the user compares them
- **Then** their details are side by side

### US-02: Compare prices

- **Given** two chosen products
- **When** the user compares them
- **Then** the cheaper one is marked

### US-03: Return a product

- **Given** a delivered order
- **When** the user asks to return it
- **Then** the user gets a return label

## Functional Requirements

- FR-001: User can browse products. Priority: must-have
- FR-002: User can sort products by price. Priority: must-have
- FR-003: User can cancel an order.
- FR-003: User can cancel part of an order. Priority: nice-to-have
- FR-004: User can pay by card. Priority: must-have
- FR-004: User can pay by bank transfer. Priority: must-have
- FR-005: User can track an order. Priority: must-have
- FR-006: User can open any page in under a second. Priority: must-have
- FR-007: User can save a basket. Priority: must-have
- FR-008: User can rate a product. Priority: must-have
