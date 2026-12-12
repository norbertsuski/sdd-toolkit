import * as assert from "node:assert/strict";
import { test } from "node:test";
import { packageVersion, run, runJson } from "./helpers.ts";

test("--version prints the package.json version", () => {
  const result = run(["--version"]);
  assert.equal(result.code, 0);
  assert.equal(result.stdout, `${packageVersion()}\n`);
  assert.equal(result.stderr, "");
});

test("--version --json prints a versioned document", () => {
  const result = runJson(["--version"]);
  assert.equal(result.code, 0);
  assert.deepEqual(result.doc, { schema_version: 1, version: packageVersion() });
});

test("--help prints usage to stdout and exits 0", () => {
  const result = run(["--help"]);
  assert.equal(result.code, 0);
  assert.match(result.stdout, /^specbound \S+ — /);
  assert.match(result.stdout, /Usage:/);
  assert.match(result.stdout, /Exit codes: 0 ok, 1 a check found problems, 2 did not run/);
  assert.equal(result.stderr, "");
});

test("-h is the same as --help", () => {
  assert.equal(run(["-h"]).stdout, run(["--help"]).stdout);
});

test("bare specbound prints usage and exits 0", () => {
  const result = run([]);
  assert.equal(result.code, 0);
  assert.equal(result.stdout, run(["--help"]).stdout);
});

test("--help --json is one document", () => {
  const result = runJson(["--help"]);
  assert.equal(result.code, 0);
  assert.equal(result.doc.schema_version, 1);
  assert.equal(result.doc.version, packageVersion());
  assert.ok(Array.isArray(result.doc.commands));
});

test("an unknown command exits 2 with the error on stderr", () => {
  const result = run(["frobnicate"]);
  assert.equal(result.code, 2);
  assert.equal(result.stdout, "");
  assert.match(result.stderr, /unknown command 'frobnicate'/);
});

test("an unknown command in --json mode exits 2 with an error document", () => {
  const result = runJson(["frobnicate"]);
  assert.equal(result.code, 2);
  assert.equal(result.doc.schema_version, 1);
  assert.equal(result.doc.command, null);
  assert.deepEqual(Object.keys(result.doc.error as object).sort(), ["code", "message"]);
  assert.equal((result.doc.error as { code: string }).code, "unknown-command");
  assert.equal(result.stderr, "");
});

test("an unknown flag exits 2", () => {
  const result = run(["--frobnicate"]);
  assert.equal(result.code, 2);
  assert.equal(result.stdout, "");
  assert.match(result.stderr, /unknown option '--frobnicate'/);
});

test("an unknown flag in --json mode exits 2 with an error document", () => {
  const result = runJson(["--frobnicate"]);
  assert.equal(result.code, 2);
  assert.equal((result.doc.error as { code: string }).code, "unknown-option");
});

test("a stray positional argument exits 2", () => {
  const result = run(["--version", "extra"]);
  assert.equal(result.code, 2);
  assert.match(result.stderr, /unexpected argument 'extra'/);
});
