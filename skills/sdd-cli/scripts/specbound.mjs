#!/usr/bin/env node
// Generated from cli/src by cli/build.mjs. Do not edit: change cli/src and run `npm run build`.

// cli/src/main.ts
import * as util from "node:util";

// cli/src/output.ts
var SCHEMA_VERSION = 1;
var EXIT_OK = 0;
var EXIT_NOT_RUN = 2;
var CliError = class extends Error {
  code;
  constructor(code, message) {
    super(message);
    this.code = code;
  }
};
function printJson(document) {
  process.stdout.write(`${JSON.stringify(document, null, 2)}
`);
}
function printText(text) {
  process.stdout.write(text.endsWith("\n") ? text : `${text}
`);
}
function reportError(json, command, error) {
  if (json) {
    printJson({
      schema_version: SCHEMA_VERSION,
      command,
      error: { code: error.code, message: error.message }
    });
  } else {
    process.stderr.write(`specbound: ${error.message}
`);
  }
  return EXIT_NOT_RUN;
}

// cli/src/version.ts
var VERSION = true ? "0.7.0" : "0.0.0-source";

// cli/src/main.ts
var MIN_NODE_MAJOR = 22;
var COMMANDS = [];
var GLOBAL_OPTIONS = {
  json: { type: "boolean" },
  help: { type: "boolean", short: "h" },
  version: { type: "boolean" }
};
var COMMAND_OPTIONS = {
  json: GLOBAL_OPTIONS.json,
  help: GLOBAL_OPTIONS.help
};
function nodeMajor() {
  return Number.parseInt(process.versions.node.split(".")[0] ?? "0", 10);
}
function helpText() {
  const width = Math.max(0, ...COMMANDS.map((command) => command.name.length));
  const commands = COMMANDS.length === 0 ? ["  (none yet)"] : COMMANDS.map((command) => `  ${command.name.padEnd(width)}  ${command.summary}`);
  return [
    `specbound ${VERSION} — command-line tool for the Specbound skill family`,
    "",
    "Usage:",
    "  specbound <command> [options]",
    "  specbound --version [--json]",
    "  specbound --help",
    "",
    "Commands:",
    ...commands,
    "",
    "Options:",
    "  --json      Print exactly one JSON document on stdout",
    "  --version   Print the version",
    "  -h, --help  Show help (also: specbound <command> --help)",
    "",
    "Exit codes: 0 ok, 1 a check found problems, 2 did not run (usage or environment error).",
    "Works offline. Sends nothing anywhere."
  ].join("\n");
}
function commandHelpText(command) {
  return [`specbound ${command.name} — ${command.summary}`, "", "Usage:", ...command.usage.map((line) => `  ${line}`)].join(
    "\n"
  );
}
function usageError(error) {
  const code = error.code;
  const message = error instanceof Error ? error.message : String(error);
  const quoted = /'([^']+)'/.exec(message)?.[1];
  const hint = "Run 'specbound --help' for usage.";
  if (code === "ERR_PARSE_ARGS_UNKNOWN_OPTION") {
    return new CliError("unknown-option", `unknown option '${quoted ?? "?"}'. ${hint}`);
  }
  if (code === "ERR_PARSE_ARGS_UNEXPECTED_POSITIONAL") {
    return new CliError("unexpected-argument", `unexpected argument '${quoted ?? "?"}'. ${hint}`);
  }
  if (code === "ERR_PARSE_ARGS_INVALID_OPTION_VALUE") {
    return new CliError("invalid-option-value", `${message.split(". ")[0] ?? message}. ${hint}`);
  }
  return new CliError("usage", `${message}. ${hint}`);
}
function main(argv) {
  const wantsJson = argv.includes("--json");
  if (nodeMajor() < MIN_NODE_MAJOR) {
    return reportError(
      wantsJson,
      null,
      new CliError(
        "node-too-old",
        `specbound needs Node.js ${MIN_NODE_MAJOR} or later (found ${process.versions.node})`
      )
    );
  }
  const first = argv[0];
  const named = first !== void 0 && !first.startsWith("-") ? first : void 0;
  const command = named === void 0 ? void 0 : COMMANDS.find((candidate) => candidate.name === named);
  if (named !== void 0 && command === void 0) {
    return reportError(
      wantsJson,
      null,
      new CliError("unknown-command", `unknown command '${named}'. Run 'specbound --help' for usage.`)
    );
  }
  const options = command === void 0 ? GLOBAL_OPTIONS : { ...COMMAND_OPTIONS, ...command.options };
  let values;
  try {
    values = util.parseArgs({
      args: command === void 0 ? argv : argv.slice(1),
      options,
      strict: true,
      allowPositionals: false
    }).values;
  } catch (error) {
    return reportError(wantsJson, command?.name ?? null, usageError(error));
  }
  const json = values.json === true;
  if (command === void 0) {
    if (values.version === true) {
      if (json) printJson({ schema_version: SCHEMA_VERSION, version: VERSION });
      else printText(VERSION);
      return EXIT_OK;
    }
    if (json) {
      printJson({
        schema_version: SCHEMA_VERSION,
        command: null,
        version: VERSION,
        usage: helpText(),
        commands: COMMANDS.map((entry) => ({ name: entry.name, summary: entry.summary, usage: entry.usage }))
      });
    } else {
      printText(helpText());
    }
    return EXIT_OK;
  }
  if (values.help === true) {
    if (json) {
      printJson({ schema_version: SCHEMA_VERSION, command: command.name, usage: command.usage });
    } else {
      printText(commandHelpText(command));
    }
    return EXIT_OK;
  }
  try {
    return command.run({ values, json, cwd: process.cwd() });
  } catch (error) {
    if (error instanceof CliError) return reportError(json, command.name, error);
    throw error;
  }
}
function run(argv) {
  try {
    return main(argv);
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error);
    return reportError(argv.includes("--json"), null, new CliError("internal-error", `internal error: ${message}`));
  }
}
process.exitCode = run(process.argv.slice(2));
export {
  main
};
