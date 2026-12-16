"use strict";
// Bootstrap glue: load only the freshly verified compiler, never a global tsc/plugin.
const fs = require("node:fs");
const path = require("node:path");
const [compiler, source, output, stage, namesJson] = process.argv.slice(2);
const ts = require(compiler);
if (ts.version !== "6.0.3") process.exit(1);
const names = JSON.parse(namesJson);
const files = names.map(name => path.join(source, name));
const libs = fs.readdirSync(path.dirname(compiler))
  .filter(name => /^lib\..*\.d\.ts$/.test(name))
  .map(name => path.join(path.dirname(compiler), name));
const allowed = new Set([...files, ...libs]);
const read = file => allowed.has(path.resolve(file)) ? fs.readFileSync(file, "utf8") : undefined;
const options = {
  target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.Node16,
  moduleResolution: ts.ModuleResolutionKind.Node16, strict: true,
  types: [], lib: ["lib.es2022.d.ts"], rootDir: source, outDir: output,
  noEmit: stage !== "emit", noEmitOnError: true,
  noUnusedLocals: stage === "lint", noUnusedParameters: stage === "lint",
  noImplicitReturns: stage === "lint", noFallthroughCasesInSwitch: stage === "lint",
};
const host = ts.createCompilerHost(options);
host.readFile = read;
host.fileExists = file => allowed.has(path.resolve(file));
host.writeFile = (file, data) => {
  const relative = path.relative(output, file);
  if (relative.startsWith("..") || path.isAbsolute(relative) || !file.endsWith(".js")) process.exit(1);
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, data);
};
if (stage === "format") {
  const service = ts.createLanguageService({
    getCompilationSettings: () => options, getScriptFileNames: () => files,
    getScriptVersion: () => "0", getScriptSnapshot: file => {
      const text = read(file); return text === undefined ? undefined : ts.ScriptSnapshot.fromString(text);
    },
    getCurrentDirectory: () => source, getDefaultLibFileName: opts => ts.getDefaultLibFilePath(opts),
    fileExists: host.fileExists, readFile: read,
  });
  for (const file of files) {
    const text = read(file);
    const edits = service.getFormattingEditsForDocument(file, {
      indentSize: 2, tabSize: 2, newLineCharacter: "\n", convertTabsToSpaces: true,
      insertSpaceAfterCommaDelimiter: true, insertSpaceAfterSemicolonInForStatements: true,
      insertSpaceBeforeAndAfterBinaryOperators: true, insertSpaceAfterKeywordsInControlFlowStatements: true,
      insertSpaceAfterOpeningAndBeforeClosingNonemptyBraces: true,
      placeOpenBraceOnNewLineForFunctions: false, placeOpenBraceOnNewLineForControlBlocks: false,
      semicolons: ts.SemicolonPreference.Insert,
    });
    if (edits.length || !text.endsWith("\n") || text.includes("\r")) process.exit(1);
  }
  service.dispose();
} else {
  // Fixed source profile: no ambient packages, extra libraries or runtime resolver.
  function localModule(specifier, file) {
    if (!ts.isStringLiteral(specifier) || !/^(\.\.?\/).*\.js$/.test(specifier.text)) process.exit(1);
    const resolved = path.resolve(path.dirname(file), specifier.text.slice(0, -3) + ".ts");
    if (!files.includes(resolved)) process.exit(1);
  }
  for (const file of files) {
    const text = read(file);
    const references = ts.preProcessFile(text);
    if (references.referencedFiles.length || references.typeReferenceDirectives.length ||
        references.libReferenceDirectives.length || references.isLibFile) process.exit(1);
    const syntax = ts.createSourceFile(file, text, ts.ScriptTarget.ES2022, true);
    function checkModules(node) {
      if ((ts.isModuleDeclaration(node) && ts.isStringLiteral(node.name)) || ts.isImportEqualsDeclaration(node)) process.exit(1);
      if ((ts.isImportDeclaration(node) || ts.isExportDeclaration(node)) && node.moduleSpecifier) localModule(node.moduleSpecifier, file);
      if (ts.isImportTypeNode(node)) {
        if (!ts.isLiteralTypeNode(node.argument)) process.exit(1);
        localModule(node.argument.literal, file);
      }
      if (ts.isCallExpression(node) && (node.expression.kind === ts.SyntaxKind.ImportKeyword ||
          (ts.isIdentifier(node.expression) && node.expression.text === "require"))) process.exit(1);
      ts.forEachChild(node, checkModules);
    }
    checkModules(syntax);
  }
  const program = ts.createProgram(files, options, host);
  if (ts.getPreEmitDiagnostics(program).length) process.exit(1);
  if (stage === "lint") {
    for (const file of files) {
      const ast = program.getSourceFile(file);
      function visit(node) {
        if (node.kind === ts.SyntaxKind.AnyKeyword || ts.isAsExpression(node) ||
            ts.isTypeAssertionExpression(node) || ts.isNonNullExpression(node)) process.exit(1);
        ts.forEachChild(node, visit);
      }
      visit(ast);
      const scanner = ts.createScanner(ts.ScriptTarget.ES2022, false, ts.LanguageVariant.Standard, read(file));
      for (let token = scanner.scan(); token !== ts.SyntaxKind.EndOfFileToken; token = scanner.scan()) {
        if ((token === ts.SyntaxKind.SingleLineCommentTrivia || token === ts.SyntaxKind.MultiLineCommentTrivia) &&
            /@ts-(ignore|expect-error|nocheck)\b/.test(scanner.getTokenText())) process.exit(1);
      }
    }
  }
  if (stage === "emit" && program.emit().emitSkipped) process.exit(1);
}
