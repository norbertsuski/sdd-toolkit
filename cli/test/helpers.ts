// Test helpers. Tests run the committed bundle as a child process, because the bundle
// is what users run. Rebuild it (`npm run build`) before running tests after a source change.
import * as childProcess from "node:child_process";
import * as fs from "node:fs";
import * as path from "node:path";
import * as url from "node:url";

export const REPO = path.resolve(path.dirname(url.fileURLToPath(import.meta.url)), "../..");
export const BUNDLE = path.join(REPO, "skills/sdd-cli/scripts/specbound.mjs");

export interface RunResult {
  code: number | null;
  stdout: string;
  stderr: string;
}

/** Runs the bundle with the given arguments from the given folder. */
export function run(args: string[], cwd: string = REPO): RunResult {
  const result = childProcess.spawnSync(process.execPath, [BUNDLE, ...args], { cwd, encoding: "utf8" });
  if (result.error) throw result.error;
  return { code: result.status, stdout: result.stdout, stderr: result.stderr };
}

/** Runs the bundle and parses its stdout as the one JSON document --json promises. */
export function runJson(args: string[], cwd: string = REPO): { code: number | null; doc: Record<string, unknown>; stderr: string } {
  const result = run([...args, "--json"], cwd);
  return { code: result.code, doc: JSON.parse(result.stdout) as Record<string, unknown>, stderr: result.stderr };
}

export function packageVersion(): string {
  const pkg = JSON.parse(fs.readFileSync(path.join(REPO, "package.json"), "utf8")) as { version: string };
  return pkg.version;
}
