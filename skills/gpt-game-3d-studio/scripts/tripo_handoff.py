"""Validate a completed Tripo MCP generate/export chain and the actual downloaded GLB.
Only a redacted audit receipt is written. Reads one local JSON document from stdin.
"""
import argparse
import json
from pathlib import Path
import sys
from assets5 import validate, require

def audit(root, file, role, faces, payload):
    task=payload['generation']['task']
    export=payload['conversion']['task']
    obj=payload['download']['export']
    require(task['status']=='success' and export['status']=='success','Both tasks must be successful')
    require(task['task_type'] in ('text_to_model','image_to_model','multiview_to_model','smart_low_poly','remesh_model','texture_model','rig_model'),
            'Expected a model-producing task')
    require(export['task_type']=='export_model','Expected export_model')
    require(obj['format'].lower()=='glb','Request GLB output')
    require(obj.get('source_model_id') and obj['source_model_id'] in (task.get('model_ids') or []),'Model ID mismatch')
    require(export.get('export_id') and export['export_id']==obj['export_id'],'Export ID mismatch')
    require(export.get('task_id') and export['task_id']==obj['task_id'],'Export task mismatch')
    _,meta=validate(root,dict(file=file,role=role,faces=faces))
    return dict(provider='Tripo',role=role,triangles=meta['triangles'],sha256=meta['sha256'],
                extensions=meta['extensions'],budget=faces,linked=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project',type=Path)
    parser.add_argument('file',help='local GLB path relative to project')
    parser.add_argument('--role',required=True)
    parser.add_argument('--faces',required=True,type=int)
    args=parser.parse_args()
    try:
        result=audit(args.project.resolve(),args.file,args.role,args.faces,json.load(sys.stdin))
        print(json.dumps(result,indent=2))
    except (OSError,ValueError,TypeError,KeyError,AttributeError) as exc:
        sys.exit('Handoff validation failed: '+str(exc))
