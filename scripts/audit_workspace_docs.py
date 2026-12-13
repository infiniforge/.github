#!/usr/bin/env python3
"""Audit local suite documentation without changing application code or dependency pins."""
from __future__ import annotations
import argparse,importlib.util,json,subprocess,sys
from pathlib import Path

spec=importlib.util.spec_from_file_location('ecosystem',Path(__file__).with_name('ecosystem.py'))
eco=importlib.util.module_from_spec(spec);spec.loader.exec_module(eco)

def candidates(workspace:Path,cid:str)->list[Path]:
    apps=sorted(p for p in workspace.iterdir()if p.is_dir()and p.name.startswith('infini'))
    paths=[workspace/cid,workspace/'infinifolder/libraries'/cid]
    # Disc/audio APIs used by current Play were developed in its own pinned checkout.
    if cid in {'libinfinivault','libinfinisound'}:paths.insert(1,workspace/'infiniplay/libraries'/cid)
    if cid=='infini-icon-theme':paths=[workspace/'infinifolder/libraries/libinfiniui/themes/icon-theme']
    paths += [p/'libraries'/cid for p in apps]
    return list(dict.fromkeys(p for p in paths if(p/'.git').exists()))

def git(root:Path,*args:str)->str:
    return subprocess.check_output(['git','-C',str(root),*args],text=True).strip()

def markdown(root:Path)->list[str]:
    names=git(root,'ls-files','--cached','--others','--exclude-standard','--','*.md').splitlines()
    return [name for name in names if not {'third_party','vendor','build','.gradle','dependencies','node_modules'}.intersection(Path(name).parts)]

def audit(workspace:Path,render:bool=False,checkouts:dict|None=None)->dict:
    data=eco.load_manifest();errors=eco.validate_manifest(data);rows=[];revisions=[]
    generated=eco.render(data)
    for component in data['components']:
        cid=component['id'];available=candidates(workspace,cid)
        if checkouts and cid in checkouts:
            selected=workspace/checkouts[cid]
            if selected not in available:available.insert(0,selected)
        elif available:selected=available[0]
        else:
            errors.append(f'{cid}: no local component checkout');continue
        if render:
            
            for copy in available:
                target=copy/'docs/ECOSYSTEM.md';target.parent.mkdir(parents=True,exist_ok=True);target.write_text(generated)
        found=eco.validate_checkout(data,cid,selected,True)
        snapshot=selected/'docs/ECOSYSTEM.md'
        if not snapshot.exists() or snapshot.read_text()!=generated:found.append(f'{cid}: generated ecosystem copy is stale')
        license_files=sorted(p.name for p in selected.glob('LICENSE*')if p.is_file())
        row=dict(id=cid,path=str(selected.relative_to(workspace)),source_revision=git(selected,'rev-parse','HEAD'),
                 status=component['status'],kind=component['kind'],version=component.get('declared_version'),
                 markdown_files=len(markdown(selected)),license_files=license_files,errors=found)
        rows.append(row);errors.extend(found)
        seen=set()
        for path in available:
            revision=git(path,'rev-parse','HEAD')
            seen.add(revision)
            # A pinned older README/API guide describes that exact revision, not main.
            # Check all its owned links; do not force main-only API files/version metadata.
            local_errors=eco.check_markdown_links(path)
            revisions.append(dict(id=cid,path=str(path.relative_to(workspace)),source_revision=revision,
                                  selected=path==selected,markdown_files=len(markdown(path)),errors=local_errors))
            errors.extend(local_errors)
    central_errors=eco.check_markdown_links(eco.ROOT);errors.extend(central_errors)
    guide=workspace/'APP_DEVELOPMENT.md'
    public_guide=eco.ROOT/'docs/app-development.md'
    if guide.exists() and public_guide.exists():
        expected=guide.read_text().replace('(infiniplay/docs/dependency-integration.md)',
          '(https://github.com/infiniforge/infiniplay/blob/main/docs/dependency-integration.md)')
        if expected!=public_guide.read_text():errors.append('Workspace and public application development guides differ')
    return dict(audited_on=data['audited_on'],components=rows,pinned_revisions=revisions,
                central_link_errors=central_errors,errors=list(dict.fromkeys(errors)),
                license_file_gaps=[row['id']for row in rows if not row['license_files']],
                scope='Local suite-owned documentation; vendor trees excluded; historical evidence retained; no app/runtime rebuild or external URL check')

def main()->int:
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--workspace',type=Path,required=True)
    p.add_argument('--checkouts',type=Path);p.add_argument('--render',action='store_true');p.add_argument('--output',type=Path)
    a=p.parse_args();mapping=json.loads(a.checkouts.read_text())if a.checkouts else None
    report=audit(a.workspace.resolve(),a.render,mapping)
    if a.output:a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(f"Audited {len(report['components'])} components, {len(report['pinned_revisions'])} physical checkout copies, "+
          f"{sum(r['markdown_files']for r in report['pinned_revisions'])} owned Markdown files")
    for error in report['errors']:print('- '+error)
    print('License-file gaps (recorded, not assigned): '+', '.join(report['license_file_gaps']))
    return 1 if report['errors']else 0
if __name__=='__main__':raise SystemExit(main())
