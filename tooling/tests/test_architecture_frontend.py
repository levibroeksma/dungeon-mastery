"""Synthetic parser cases for the fresh-gated native architecture fixture runner.

Importing/collecting these cases never loads Node, packages or a saved gate report.
The production wrapper owns fresh materialization and input/tool snapshots around
each driver invocation. Cases marked rejected must yield the fixed generic error.
"""


def collect_frontend_fixtures():
    """Return independent payloads and expected parser observations, not permits."""
    def case(name, text, *, path='apps/web/src/pages/Example.ts', imports=(),
             functions=None, branches=None, rejected=False):
        expected = {'rejected': rejected}
        if not rejected:
            expected.update(path=path, imports=[{'specifier': s, 'kind': k} for s, k in imports])
            if functions is not None:
                expected['complexity'] = {'functions': functions, 'branches': branches}
        return {'name': name, 'payload': {'files': [{'path': path, 'text': text}]},
                'expected': expected}

    return (
        case('static-edges', 'import "./side.ts";\nimport type { Value } from "./types.ts";\n'
             'export { value } from "../domains/one/index.ts";\n'
             'type Lazy = import("./lazy.ts").Value;\nconst next = import("./next.ts");\n',
             imports=(('./side.ts', 'import'), ('./types.ts', 'import'),
                      ('../domains/one/index.ts', 'export'), ('./lazy.ts', 'import'),
                      ('./next.ts', 'dynamic')), functions=0, branches=0),
        case('text-is-not-an-edge', '// import "./comment.ts"\n'
             'const text = \'import("./text.ts")\';\n'
             'const template = `export * from "./template.ts"`;\n',
             functions=0, branches=0),
        case('template-expression-is-an-edge', 'const text = `value ${import("./real.ts")}`;\n',
             imports=(('./real.ts', 'dynamic'),)),
        case('complexity-observation', 'export function choose(ok: boolean) {\n'
             'if (ok) { return 1; } return 0;\n}\n', functions=1, branches=1),
        case('both-vue-scripts', '<script lang="ts">\nimport "./normal.ts";\n</script>\n'
             '<script setup lang="ts">\nimport "./setup.ts";\n</script>\n'
             '<template><p>import("./display.ts")</p></template>\n',
             path='apps/web/src/pages/Example.vue',
             imports=(('./normal.ts', 'import'), ('./setup.ts', 'import')),
             functions=0, branches=0),
        case('vue-javascript', '<script>import "./plain.ts";</script><template><p /></template>',
             path='apps/web/src/pages/Example.vue', imports=(('./plain.ts', 'import'),)),
        case('computed-dynamic', 'const name = "./x.ts"; import(name);', rejected=True),
        case('template-dynamic', 'import(`./x.ts`);', rejected=True),
        case('require-call', 'const x = require("./x.ts");', rejected=True),
        case('require-member', 'const x = require.resolve("./x.ts");', rejected=True),
        case('import-equals', 'import x = require("./x.ts");', rejected=True),
        case('commonjs-export', 'module.exports = {};', rejected=True),
        case('commonjs-exports', 'exports.value = 1;', rejected=True),
        case('export-equals', 'const x = {}; export = x;', rejected=True),
        case('triple-reference', '/// <reference path="./x.ts" />\nexport {};', rejected=True),
        case('type-reference', '/// <reference types="node" />\nexport {};', rejected=True),
        case('malformed-ts', 'import { from "./x.ts";', rejected=True),
        case('malformed-vue-script', '<script setup lang="ts">const x = ;</script>',
             path='apps/web/src/pages/Example.vue', rejected=True),
        case('malformed-sfc', '<script>const x = 1;</script><script>const y = 2;</script>',
             path='apps/web/src/pages/Example.vue', rejected=True),
        case('external-script', '<script src="./external.ts"></script>',
             path='apps/web/src/pages/Example.vue', rejected=True),
        case('external-template', '<template src="./external.html"></template>',
             path='apps/web/src/pages/Example.vue', rejected=True),
        case('external-style', '<template><p /></template><style src="./external.css"></style>',
             path='apps/web/src/pages/Example.vue', rejected=True),
        case('external-custom-block', '<template><p /></template><docs src="./external.md"></docs>',
             path='apps/web/src/pages/Example.vue', rejected=True),
        case('generic-import-constraint', '<script setup lang="ts" '
             'generic="T extends import(\'./hidden.ts\').Value">const value = 1;</script>',
             path='apps/web/src/pages/Example.vue', rejected=True),
        case('inline-nonscript-blocks', '<template><p>Inline text</p></template>'
             '<style>p { color: red; }</style><docs>Inline documentation</docs>',
             path='apps/web/src/pages/Example.vue', functions=0, branches=0),
        case('unsupported-language', '<script lang="coffee">x = 1</script>',
             path='apps/web/src/pages/Example.vue', rejected=True),
        case('ambient-module', 'declare module "hidden" { export const x: number; }', rejected=True),
        case('unsafe-path', 'export {};', path='../outside.ts', rejected=True),
    )


def prove_native_frontend():
    """Explicit only: closed first-party batch through one fresh complete gate."""
    import json
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from architecture import _extract_batches
    from architecture_rules import analyze_frontend
    cases=list(collect_frontend_fixtures())
    def file(path,text):return {'path':'apps/web/src/'+path,'text':text}
    base=[file('domains/one/index.ts','export const value = 1;\n'),
          file('pages/Page.ts','import { value } from "../domains/one/index.js";\n')]
    integrated=[
        {'name':'valid-public-boundary','payload':{'files':base},'reason':None},
        {'name':'private-domain-boundary','payload':{'files':[
            file('domains/one/private.ts','export const value = 1;\n'),
            file('design-system/Field.ts','import { value } from "../domains/one/private.js";\n')]},
         'reason':'forbidden-frontend-boundary'},
        {'name':'actual-import-cycle','payload':{'files':[
            file('shared/one.ts','import "./two.js";\n'),
            file('shared/two.ts','export * from "./one.js";\n')]},'reason':'dependency-cycle'},
        {'name':'duplicate-candidate-not-a-failure','payload':{'files':[
            file('shared/one.ts','export function calculate(value: number): number {\n'+
                 ''.join('  const result'+str(i)+' = value + '+str(i)+';\n' for i in range(10))+
                 '  return value;\n}\n'),
            file('shared/two.ts','export function calculate(value: number): number {\n'+
                 ''.join('  const result'+str(i)+' = value + '+str(i)+';\n' for i in range(10))+
                 '  return value;\n}\n')]},'reason':None,'duplicates':True},
    ]
    payloads=[c['payload'] for c in cases+integrated]
    results,evidence=_extract_batches(payloads)
    assert len(results)==len(payloads)
    for case,result in zip(cases,results):
        expected=case['expected']
        assert result['rejected'] is expected['rejected'],case['name']
        if not expected['rejected']:
            assert len(result['files'])==1,case['name']
            row=result['files'][0]
            assert row['path']==expected['path'] and row['imports']==expected['imports'],case['name']
            if 'complexity' in expected:assert row['complexity']==expected['complexity'],case['name']
        print('ARCHITECTURE PARSER PASS:',case['name'])
    for case,result in zip(integrated,results[len(cases):]):
        assert not result['rejected'],case['name']
        if case.get('reason')=='forbidden-frontend-boundary':
            for row in result['files']:row['category']='generated'
        report=analyze_frontend(result['files'])
        if case['reason']:assert case['reason'] in {f['reason'] for f in report['findings']},case['name']
        else:assert not report['findings'],case['name']
        if case.get('duplicates'):assert report['duplicates'],case['name']
        print('ARCHITECTURE RULE PASS:',case['name'])
    print('ARCHITECTURE FRESH PROOF:',json.dumps(evidence,sort_keys=True))


if __name__=='__main__':prove_native_frontend()
