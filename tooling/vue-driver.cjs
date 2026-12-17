"use strict";
// Only reviewed, freshly materialized package paths; never global bins or plugins.
const fs = require("node:fs");
const path = require("node:path");
const [modules, source, config, stage, namesJson] = process.argv.slice(2);
const ts = require(path.join(modules, "typescript/lib/typescript.js"));
const sfc = require(path.join(modules, "@vue/compiler-sfc/dist/compiler-sfc.cjs.js"));
for (const [name, version] of [["typescript", "6.0.3"], ["vue-tsc", "3.4.1"], ["vue", "3.5.47"]]) {
  if (require(path.join(modules, name, "package.json")).version !== version) process.exit(1);
}
const dom = require(path.join(modules, "@vue/compiler-dom/dist/compiler-dom.cjs.js"));
const names = JSON.parse(namesJson);
const files = new Set(names.map(name => path.join(source, name)));
const scripts = [];
function reject() { process.exit(1); }
function importTarget(specifier, file) {
  if (!ts.isStringLiteral(specifier)) reject();
  if (specifier.text === "vue" && !file.startsWith(path.join(source, "logic") + path.sep)) return;
  if (!/^\.\.?\//.test(specifier.text)) reject();
  let target = path.resolve(path.dirname(file), specifier.text);
  if (target.endsWith(".js")) target = target.slice(0, -3) + ".ts";
  if (!files.has(target)) reject();
  // Executable logic is wholly separate and cannot import Vue/application files.
  if (file.startsWith(path.join(source, "logic") + path.sep) &&
      !target.startsWith(path.join(source, "logic") + path.sep)) reject();
}
// Inspect only parsed expressions/directives/comments; display text has no lint role.
function templateExpression(content, mode = "expression") {
  const wrapped = mode === "slot" ? `(${content}) => {}` : `(${content});`;
  let ast = ts.createSourceFile("template.ts", wrapped, ts.ScriptTarget.ES2022, true);
  if (ast.parseDiagnostics.length && mode === "on") {
    ast = ts.createSourceFile("template.ts", `() => {${content}}`, ts.ScriptTarget.ES2022, true);
  }
  // Vue remains authoritative for syntax outside this deliberately bounded lint.
  if (ast.parseDiagnostics.length) return;
  function visit(node) {
    if (node.kind === ts.SyntaxKind.AnyKeyword || ts.isAsExpression(node) ||
        ts.isTypeAssertionExpression(node) || ts.isNonNullExpression(node) ||
        ts.isSatisfiesExpression(node) || (ts.isIdentifier(node) && node.text === "$any")) reject();
    ts.forEachChild(node, visit);
  }
  visit(ast);
  const scanner = ts.createScanner(ts.ScriptTarget.ES2022, false, ts.LanguageVariant.Standard, content);
  for (let token = scanner.scan(); token !== ts.SyntaxKind.EndOfFileToken; token = scanner.scan()) {
    if ((token === ts.SyntaxKind.SingleLineCommentTrivia || token === ts.SyntaxKind.MultiLineCommentTrivia) &&
        /@ts-(ignore|expect-error|nocheck)\b/.test(scanner.getTokenText())) reject();
  }
}
function checkTemplate(content) {
  const ast = dom.parse(content, { comments: true });
  const directives = new Set(["if", "else", "else-if", "for", "on", "bind", "model", "show", "text", "html", "once", "cloak", "memo", "slot"]);
  function visit(node) {
    if (node.type === dom.NodeTypes.COMMENT && /@(?:vue-(?:ignore|skip|expect-error|generic)|ts-(?:ignore|expect-error|nocheck))\b/.test(node.content)) reject();
    if (node.type === dom.NodeTypes.INTERPOLATION && stage === "lint") templateExpression(node.content.content);
    if (node.type === dom.NodeTypes.ELEMENT) {
      // Vue consumes v-pre before exposing props. Inspect only this parsed
      // element's opening tag, excluding quoted attribute values and text.
      const opening = node.loc.source.match(/^<(?:"[^"]*"|'[^']*'|[^'">])*>/);
      if (!opening || /\sv-pre(?=[\s=/:>.]|$)/.test(opening[0].replace(/"[^"]*"|'[^']*'/g, '""'))) reject();
      for (const prop of node.props) {
        if (prop.type === dom.NodeTypes.ATTRIBUTE && prop.name === "v-pre") reject();
        if (prop.type !== dom.NodeTypes.DIRECTIVE) continue;
        if (!directives.has(prop.name)) reject();
        if (prop.name === "for") {
          const loop = prop.forParseResult;
          if (!loop) reject();
          for (const alias of [loop.value, loop.key, loop.index]) {
            if (alias && !/^[A-Za-z_$][A-Za-z0-9_$]*$/.test(alias.content)) reject();
          }
          if (stage === "lint") templateExpression(loop.source.content);
        }
        if (stage !== "lint") continue;
        if (prop.arg && !prop.arg.isStatic) templateExpression(prop.arg.content);
        if (prop.exp && prop.name !== "for") templateExpression(prop.exp.content, prop.name);
      }
    }
    if (node.children) for (const child of node.children) visit(child);
  }
  visit(ast);
}
for (const name of names) {
  const file = path.join(source, name);
  const text = fs.readFileSync(file, "utf8");
  if (!text.endsWith("\n") || /\r|\t|[ \t]+$/m.test(text)) reject();
  if (name.endsWith(".vue")) {
    // Match the official language-core SFC parser's root comment boundary.
    // Root @key JSON comments can override even a fixed private tsconfig.
    const root = dom.parse(text, { parseMode: "sfc", comments: true,
      isNativeTag: () => true, isPreTag: () => true });
    for (const child of root.children) {
      if (child.type === dom.NodeTypes.COMMENT && /^\s*@/m.test(child.content)) reject();
    }
    const parsed = sfc.parse(text, { filename: file });
    const d = parsed.descriptor;
    if (parsed.errors.length || d.styles.length || d.customBlocks.length || d.script ||
        !d.scriptSetup || !d.template || d.scriptSetup.lang !== "ts") reject();
    if (Object.keys(d.scriptSetup.attrs).some(key => !["setup", "lang"].includes(key)) ||
        Object.keys(d.template.attrs).length) reject();
    checkTemplate(d.template.content);
    scripts.push([file, d.scriptSetup.content.replace(/^\n/, "")]);
  } else {
    scripts.push([file, text]);
  }
}
for (const [file, text] of scripts) {
  const syntax = ts.createSourceFile(file + ".ts", text, ts.ScriptTarget.ES2022, true);
  const pre = ts.preProcessFile(text);
  if (pre.referencedFiles.length || pre.typeReferenceDirectives.length || pre.libReferenceDirectives.length || pre.isLibFile) reject();
  function visit(node) {
    if ((ts.isModuleDeclaration(node) && ts.isStringLiteral(node.name)) || ts.isImportEqualsDeclaration(node)) reject();
    if ((ts.isImportDeclaration(node) || ts.isExportDeclaration(node)) && node.moduleSpecifier) importTarget(node.moduleSpecifier, file);
    if (ts.isImportTypeNode(node)) {
      if (!ts.isLiteralTypeNode(node.argument)) reject();
      importTarget(node.argument.literal, file);
    }
    if (ts.isCallExpression(node) && (node.expression.kind === ts.SyntaxKind.ImportKeyword ||
        (ts.isIdentifier(node.expression) && node.expression.text === "require"))) reject();
    if (stage === "lint" && (node.kind === ts.SyntaxKind.AnyKeyword || ts.isAsExpression(node) ||
        ts.isTypeAssertionExpression(node) || ts.isNonNullExpression(node))) reject();
    ts.forEachChild(node, visit);
  }
  visit(syntax);
  const scanner = ts.createScanner(ts.ScriptTarget.ES2022, false, ts.LanguageVariant.Standard, text);
  for (let token = scanner.scan(); token !== ts.SyntaxKind.EndOfFileToken; token = scanner.scan()) {
    if ((token === ts.SyntaxKind.SingleLineCommentTrivia || token === ts.SyntaxKind.MultiLineCommentTrivia) &&
        /@ts-(ignore|expect-error|nocheck)\b/.test(scanner.getTokenText())) reject();
  }
  if (stage === "format") {
    const virtual = file + ".ts";
    const service = ts.createLanguageService({
      getCompilationSettings: () => ({}), getScriptFileNames: () => [virtual],
      getScriptVersion: () => "0", getScriptSnapshot: name => name === virtual ? ts.ScriptSnapshot.fromString(text) : undefined,
      getCurrentDirectory: () => source, getDefaultLibFileName: () => "lib.d.ts",
      fileExists: name => name === virtual, readFile: name => name === virtual ? text : undefined,
    });
    const edits = service.getFormattingEditsForDocument(virtual, {
      indentSize: 2, tabSize: 2, newLineCharacter: "\n", convertTabsToSpaces: true,
      insertSpaceAfterCommaDelimiter: true, insertSpaceAfterSemicolonInForStatements: true,
      insertSpaceBeforeAndAfterBinaryOperators: true, insertSpaceAfterKeywordsInControlFlowStatements: true,
      insertSpaceAfterOpeningAndBeforeClosingNonemptyBraces: true,
      placeOpenBraceOnNewLineForFunctions: false, placeOpenBraceOnNewLineForControlBlocks: false,
      semicolons: ts.SemicolonPreference.Insert,
    });
    service.dispose();
    if (edits.length) reject();
  }
}
if (stage === "typecheck") {
  process.argv = [process.execPath, path.join(modules, "vue-tsc/index.js"), "--project", config, "--pretty", "false"];
  require(path.join(modules, "vue-tsc/index.js")).run(path.join(modules, "typescript/lib/tsc.js"));
} else if (!["format", "lint"].includes(stage)) {
  reject();
}
