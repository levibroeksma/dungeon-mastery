"""Basic source boundaries and review signals; no application execution."""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

from architecture_rules import analyze_frontend, analyze_cargo
from dependency_json import loads as read_json
from native_process import NativeProcessRejected, run_captured
from native_typescript import _node, _hash, _tree
from native_vue import _approval_clock
from vue_typecheck_toolchain import materialize

REPO = Path(__file__).resolve().parents[1]
TOOLING = Path(__file__).resolve().parent
MAX_FILE = 2 * 1024 * 1024
MAX_TOTAL = 8 * 1024 * 1024
MAX_FILES = 128


class ArchitectureRejected(ValueError):
    """Required source or parser proof is unavailable; no empty green fallback."""


def _require(condition):
    if not condition:
        raise ArchitectureRejected('Architecture inputs or parser evidence rejected')


def _read(path, limit=MAX_FILE):
    _require(path.is_file() and not any(p.is_symlink() for p in (path,*path.parents)))
    with path.open('rb') as stream: body=stream.read(limit+1)
    _require(len(body)<=limit)
    return body


def _safe_path(name):
    return (isinstance(name,str) and re.fullmatch(r'[A-Za-z0-9_./-]+',name)
            and all(part and not part.startswith('.') for part in name.split('/')))


def _validate_records(payload, report):
    _require(type(report) is dict and report.keys()=={'files'} and type(report['files']) is list)
    expected={row['path'] for row in payload['files']};actual=set()
    for row in report['files']:
        _require(type(row) is dict and row.keys()=={'path','imports','complexity','tokens'})
        _require(type(row['path']) is str and row['path'] in expected and row['path'] not in actual)
        actual.add(row['path'])
        _require(type(row['imports']) is list and type(row['tokens']) is list
                 and all(type(token) is str for token in row['tokens']))
        for edge in row['imports']:
            _require(type(edge) is dict and edge.keys()=={'specifier','kind'}
                     and type(edge['specifier']) is str and bool(edge['specifier'])
                     and edge['kind'] in ('import','export','dynamic','reference'))
        counts=row['complexity']
        _require(type(counts) is dict and counts.keys()=={'functions','branches'}
                 and all(type(value) is int and 0<=value<=1000000 for value in counts.values()))
    _require(actual==expected)
    return report['files']


def _extract_batches(payloads):
    """One fresh invocation for a closed snapshotted batch, never saved evidence."""
    try:
        encoded=tuple(json.dumps(p,sort_keys=True).encode() for p in payloads)
        _require(0<len(encoded)<=128 and all(len(b)<=MAX_TOTAL for b in encoded))
        node=_node();node_sha=_hash(node);approval=_approval_clock();approval()
        original_driver=TOOLING/'architecture-driver.cjs';driver_bytes=_read(original_driver)
        with tempfile.TemporaryDirectory(prefix='dm-architecture-') as temp:
            base=Path(temp);home=base/'home';home.mkdir()
            env={'PATH':str(node.parent)+os.pathsep+os.defpath,'HOME':str(home),
                 'TMPDIR':temp,'LANG':'C.UTF-8','NODE_DISABLE_COMPILE_CACHE':'1'}
            version=run_captured([str(node),'--version'],cwd=base,env=env)
            _require(re.fullmatch(r'v(?:2[0-9]|[3-9][0-9])\.[0-9]+\.[0-9]+',version))
            approval();workspace=base/'compiler';evidence=materialize(workspace);approval()
            modules=workspace/'node_modules';payload=_tree(modules)
            _require({'typescript/lib/typescript.js','@vue/compiler-sfc/dist/compiler-sfc.cjs.js'}<=payload.keys())
            _require(_read(original_driver)==driver_bytes)
            driver=base/'driver.cjs';driver.write_bytes(driver_bytes)
            def unchanged():
                approval()
                _require(_hash(node)==node_sha and _tree(modules)==payload
                         and _read(driver)==driver_bytes and _read(original_driver)==driver_bytes
                         and tuple(json.dumps(p,sort_keys=True).encode() for p in payloads)==encoded)
            results=[]
            for index,body in enumerate(encoded):
                inputs=base/f'input-{index}.json';inputs.write_bytes(body)
                unchanged()
                try:
                    output=run_captured([str(node),'--no-addons',str(driver),str(modules),str(inputs)],cwd=base,env=env)
                except NativeProcessRejected as error:
                    unchanged();_require(_read(inputs,MAX_TOTAL)==body)
                    if error.reason!='exit': raise ArchitectureRejected('Parser process unavailable') from None
                    results.append({'rejected':True});continue
                unchanged();_require(_read(inputs,MAX_TOTAL)==body)
                records=_validate_records(payloads[index],read_json(output))
                results.append({'rejected':False,'files':records})
            unchanged()
            return results,{'security':evidence['security'],'installation':evidence['installation'],
                            'node_sha256':node_sha,'driver_sha256':hashlib.sha256(driver_bytes).hexdigest()}
    except ArchitectureRejected: raise
    except (OSError,ValueError,KeyError,TypeError,RecursionError,NativeProcessRejected):
        raise ArchitectureRejected('Architecture source/tool/evidence unavailable') from None


def _inventory(root):
    _require(root==REPO and root.is_dir() and not root.is_symlink())
    inputs={};src=root/'apps/web/src'
    for candidate in (src,root/'crates',root/'apps/api',root/'Cargo.toml'):
        _require(not any(p.is_symlink() for p in (candidate,*candidate.parents)))
    if src.exists():
        _require(src.is_dir() and not src.is_symlink())
        for path in sorted(src.rglob('*')):
            _require(not path.is_symlink())
            if path.is_dir(): continue
            name=path.relative_to(root).as_posix()
            _require(_safe_path(name) and (path.suffix in ('.ts','.vue') or path.name=='source-classification.json'))
            inputs[name]=_read(path)
    cargo=[]
    for parent in (root/'crates',root/'apps/api'):
        if parent.exists():
            for path in parent.rglob('*'):
                if any(p in ('target','node_modules','dist','.git') for p in path.relative_to(parent).parts): continue
                _require(not path.is_symlink())
                if path.name=='Cargo.toml':cargo.append(path)
                elif path.suffix=='.rs' or path.name=='source-classification.json':
                    name=path.relative_to(root).as_posix();_require(_safe_path(name));inputs[name]=_read(path)
    if (root/'Cargo.toml').exists():cargo.append(root/'Cargo.toml')
    for path in cargo:
        name=path.relative_to(root).as_posix();_require(_safe_path(name))
        inputs[name]=_read(path)
        role=path.parent/'architecture-role.json'
        _require(not role.is_symlink())
        if role.exists():inputs[role.relative_to(root).as_posix()]=_read(role)
    _require(len(inputs)<=MAX_FILES and sum(map(len,inputs.values()))<=MAX_TOTAL)
    return inputs


def _categories(inputs, scope, names):
    prefix=scope+'/' if scope else ''
    categories={name:'handwritten' for name in names}
    raw=inputs.get(prefix+'source-classification.json')
    if raw is None:return categories
    data=read_json(raw);_require(type(data) is dict and data.keys()<={'generated','fixtures'})
    selected=set()
    for kind,paths in data.items():
        _require(type(paths) is dict)
        for name,reason in paths.items():
            _require(_safe_path(name) and type(reason) is str and bool(reason.strip()))
            path=prefix+name
            _require(path in categories and path not in selected);selected.add(path)
            categories[path]='fixture' if kind=='fixtures' else 'generated'
    return categories


def _rust_signals(inputs, manifests):
    names=sorted(name for name in inputs if name.endswith('.rs'))
    categories={name:'handwritten' for name in names};owners={};findings=[]
    for name in names:
        matches=[str(Path(m).parent) for m in manifests
                 if str(Path(m).parent)=='.' or name.startswith(str(Path(m).parent)+'/')]
        if matches:owners[name]=max(matches,key=len)
        else:findings.append({'reason':'unowned-rust-source','path':name,'target':''})
    for owner in {str(Path(m).parent) for m in manifests}:
        selected=[name for name in names if owners.get(name)==owner]
        categories.update(_categories(inputs,'' if owner=='.' else owner,selected))
    metrics=[];chunks=defaultdict(list)
    for name in names:
        text=inputs[name].decode('utf-8');lines=text.splitlines()
        metrics.append({'path':name,'category':categories[name],'bytes':len(inputs[name]),
                        'physical_lines':len(lines),'nonblank_lines':sum(bool(x.strip()) for x in lines)})
        normalized=[(i+1,' '.join(line.split())) for i,line in enumerate(lines) if line.strip()]
        for offset in range(max(0,len(normalized)-5)):
            chunk='\n'.join(line for _,line in normalized[offset:offset+6])
            digest=hashlib.sha256(chunk.encode()).hexdigest()
            if len(chunks[digest])<16:
                chunks[digest].append({'path':name,'line':normalized[offset][0],'category':categories[name]})
    candidates=[{'fingerprint':key,'lines':6,'occurrences':value} for key,value in sorted(chunks.items()) if len(value)>1]
    return {'source_metrics':metrics,'duplicates':candidates[:100],
            'duplicate_candidates_truncated':len(candidates)>100,
            'analyzed_source_files':len(names),'findings':findings,
            'complexity_profile':'raw-file-size-no-rust-function-or-cyclomatic-claim',
            'excluded_build_directory_names':['.git','dist','node_modules','target']}


def inspect_project(project):
    try:
        root=Path(project).absolute();inputs=_inventory(root)
        rows=[{'path':name,'text':body.decode('utf-8')} for name,body in sorted(inputs.items())
              if name.startswith('apps/web/src/') and name.endswith(('.ts','.vue'))]
        categories=_categories(inputs,'apps/web/src',[row['path'] for row in rows])
        evidence=None
        if rows:
            reports,evidence=_extract_batches([{'files':rows}]);_require(not reports[0]['rejected'])
            records=reports[0]['files']
            for row in records: row['category']=categories[row['path']]
            front=analyze_frontend(records)
        else:front={'findings':[],'edges':[],'duplicates':[],'complexity':[]}
        front.update(status='complete' if rows else 'not-applicable',analyzed_files=len(rows))
        manifests={name:body for name,body in inputs.items() if name.endswith('Cargo.toml')}
        roles={}
        for name in manifests:
            role=(Path(name).parent/'architecture-role.json').as_posix()
            if role in inputs: roles[name]=read_json(inputs[role])
        back=analyze_cargo(manifests,roles)
        signals=_rust_signals(inputs,manifests)
        back['findings'].extend(signals.pop('findings'));back.update(signals)
        back.update(status='complete' if manifests or signals['analyzed_source_files'] else 'not-applicable',analyzed_manifests=len(manifests),
                    source_profile='direct-cargo-crate-declarations-no-rust-ast')
        _require(_inventory(root)==inputs)
        return {'profile':'basic-architecture-review-signals','checked_at':datetime.now(timezone.utc).isoformat(),
                'frontend':front,'backend':back,'parser_evidence':evidence,
                'findings':front['findings']+back['findings']}
    except ArchitectureRejected: raise
    except (OSError,ValueError,KeyError,TypeError,RecursionError):
        raise ArchitectureRejected('Architecture input evidence unavailable') from None


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project',required=True,type=Path);args=parser.parse_args()
    try:report=inspect_project(args.project)
    except ArchitectureRejected as error:
        print('BLOCKED: '+str(error));return 1
    print(json.dumps(report,sort_keys=True));return int(bool(report['findings']))


if __name__=='__main__':raise SystemExit(main())
