"use strict";
// Caller proves fresh tool/source bytes and runs physical Node with --no-addons.
// This program parses supplied text only: no resolver, application or plugins.
const fs = require("node:fs");
const path = require("node:path");
const FAILURE = "Architecture parser rejected input.\n";
function reject() { throw new Error("rejected"); }

function readPayload(filename) {
  if (!filename || !fs.lstatSync(filename).isFile()) reject();
  const bytes = fs.readFileSync(filename);
  if (bytes.length > 8 * 1024 * 1024) reject();
  const payload = JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(bytes));
  if (!payload || Object.keys(payload).join() !== "files" || !Array.isArray(payload.files) ||
      payload.files.length > 128) reject();
  const seen = new Set();
  for (const file of payload.files) {
    if (!file || Object.keys(file).sort().join() !== "path,text" ||
        typeof file.path !== "string" || typeof file.text !== "string" ||
        !/^[A-Za-z0-9_.\/-]+\.(?:ts|vue)$/.test(file.path) ||
        file.path.startsWith("/") || file.path.split("/").some(part => !part || part === "." || part === "..") ||
        seen.has(file.path) || Buffer.byteLength(file.text, "utf8") > 2 * 1024 * 1024) reject();
    seen.add(file.path);
  }
  return payload;
}

function parseFile(file, ts, sfc) {
  const result = { path: file.path, imports: [], complexity: { functions: 0, branches: 0 }, tokens: [] };
  function edge(specifier, kind) {
    if (!specifier || !ts.isStringLiteral(specifier) || !specifier.text || specifier.text.includes("\0")) reject();
    result.imports.push({ specifier: specifier.text, kind });
  }
  function script(text, language) {
    const syntax = ts.createSourceFile(file.path + (language === "js" ? ".js" : ".ts"), text,
      ts.ScriptTarget.Latest, true, language === "js" ? ts.ScriptKind.JS : ts.ScriptKind.TS);
    if (syntax.parseDiagnostics.length) reject();
    // TypeScript's parser records reference directives outside its AST children.
    if (syntax.referencedFiles.length || syntax.typeReferenceDirectives.length ||
        syntax.libReferenceDirectives.length || syntax.hasNoDefaultLib) reject();
    function visit(node) {
      if (ts.isImportEqualsDeclaration(node) ||
          (ts.isExportAssignment(node) && node.isExportEquals) ||
          (ts.isModuleDeclaration(node) && ts.isStringLiteral(node.name))) reject();
      if (ts.isImportDeclaration(node)) edge(node.moduleSpecifier, "import");
      if (ts.isExportDeclaration(node) && node.moduleSpecifier) edge(node.moduleSpecifier, "export");
      if (ts.isImportTypeNode(node)) {
        if (!ts.isLiteralTypeNode(node.argument)) reject();
        edge(node.argument.literal, "import");
      }
      if (ts.isCallExpression(node) && node.expression.kind === ts.SyntaxKind.ImportKeyword) {
        if (node.arguments.length !== 1) reject();
        edge(node.arguments[0], "dynamic");
      }
      // CommonJS is outside this static ESM profile, including aliased require.
      // Reject these identifier uses conservatively rather than infer scopes.
      if (ts.isIdentifier(node) && ["require", "module", "exports"].includes(node.text)) reject();
      if (ts.isFunctionLike(node) && node.body) result.complexity.functions++;
      if ([ts.SyntaxKind.IfStatement, ts.SyntaxKind.ConditionalExpression,
        ts.SyntaxKind.ForStatement, ts.SyntaxKind.ForInStatement, ts.SyntaxKind.ForOfStatement,
        ts.SyntaxKind.WhileStatement, ts.SyntaxKind.DoStatement, ts.SyntaxKind.CaseClause,
        ts.SyntaxKind.CatchClause].includes(node.kind) ||
        (ts.isBinaryExpression(node) && [ts.SyntaxKind.AmpersandAmpersandToken,
          ts.SyntaxKind.BarBarToken, ts.SyntaxKind.QuestionQuestionToken].includes(node.operatorToken.kind))) {
        result.complexity.branches++;
      }
      // AST leaves omit comments/trivia and preserve literal/identifier content.
      // These are duplicate-candidate observations, not full lexical equivalence.
      let children = 0;
      ts.forEachChild(node, child => { children++; visit(child); });
      if (!children && node.kind !== ts.SyntaxKind.EndOfFileToken && node.kind !== ts.SyntaxKind.SourceFile) {
        result.tokens.push(node.getText(syntax));
      }
    }
    visit(syntax);
  }
  if (file.path.endsWith(".vue")) {
    const parsed = sfc.parse(file.text, { filename: file.path });
    if (parsed.errors.length) reject();
    const descriptor = parsed.descriptor;
    const blocks = [descriptor.script, descriptor.scriptSetup, descriptor.template,
      ...descriptor.styles, ...descriptor.customBlocks].filter(Boolean);
    if (blocks.some(block => Object.hasOwn(block.attrs, "src"))) reject();
    // Template/style/custom-block asset imports are outside the script graph.
    for (const block of [descriptor.script, descriptor.scriptSetup]) {
      if (!block) continue;
      // Generic constraints and other script attributes can introduce semantics
      // outside the script content AST. Keep this profile deliberately closed.
      if (Object.keys(block.attrs).some(name => !["lang", "setup"].includes(name)) ||
          (block.lang !== undefined && !["ts", "js"].includes(block.lang))) reject();
      script(block.content, block.lang || "js");
    }
  } else {
    script(file.text, "ts");
  }
  return result;
}

try {
  if (process.argv.length !== 4) reject();
  const [modules, input] = process.argv.slice(2);
  if (!path.isAbsolute(modules)) reject();
  const payload = readPayload(input);
  // Fixed admitted entries only; no package-supplied config/loader discovery.
  for (const [name, version] of [["typescript", "6.0.3"], ["@vue/compiler-sfc", "3.5.47"]]) {
    if (JSON.parse(fs.readFileSync(path.join(modules, name, "package.json"), "utf8")).version !== version) reject();
  }
  const ts = require(path.join(modules, "typescript/lib/typescript.js"));
  const sfc = require(path.join(modules, "@vue/compiler-sfc/dist/compiler-sfc.cjs.js"));
  process.stdout.write(JSON.stringify({ files: payload.files.map(file => parseFile(file, ts, sfc)) }));
} catch (_) {
  process.stderr.write(FAILURE);
  process.exitCode = 1;
}
