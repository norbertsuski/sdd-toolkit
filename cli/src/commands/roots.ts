// `specbound roots [--dir <path>] [--json]`: list context roots, read-only.
import { type Command, EXIT_OK, SCHEMA_VERSION, printJson, printText, printWarning } from "../output.ts";
import { discover } from "../roots.ts";

export const rootsCommand: Command = {
  name: "roots",
  summary: "List context/ roots with their layout and apps, and mark the nearest (read-only)",
  usage: [
    "specbound roots [--dir <path>] [--json]",
    "",
    "Searches from --dir, else from the nearest folder above the current one that has .git,",
    "else from the current folder. Skips node_modules, .git, dist, build, .next and coverage.",
  ],
  options: { dir: { type: "string" } },

  run({ values, json, cwd }) {
    const dir = typeof values.dir === "string" ? values.dir : undefined;
    const { searchRoot, roots, warnings } = discover(cwd, dir);

    if (json) {
      printJson({ schema_version: SCHEMA_VERSION, command: "roots", search_root: searchRoot, roots, warnings });
      return EXIT_OK;
    }

    if (roots.length === 0) {
      printText(`No context roots found under ${searchRoot}. Run /sdd-init to create one.`);
    } else {
      const pathWidth = Math.max(...roots.map((root) => root.path.length));
      const lines = roots.map((root) => {
        const parts = [root.path.padEnd(pathWidth), root.layout.padEnd(6)];
        if (root.layout === "legacy") parts.push(`apps: ${root.apps.length > 0 ? root.apps.join(", ") : "(none)"}`);
        if (root.nearest) parts.push("(nearest)");
        return parts.join("  ").trimEnd();
      });
      printText(lines.join("\n"));
    }
    for (const warning of warnings) printWarning(`${warning.path}: ${warning.message}`);
    return EXIT_OK;
  },
};
