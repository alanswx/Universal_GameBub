#!/usr/bin/env python3
"""Check bounded firmware metadata fields before making an SD-card bundle.

Limits: Game Bub reference-metadata and firmware origin/v1.1-beta info.rs.
Firmware v1.1 rejects a core.json without a top-level min_firmware.
ArrayString capacities count UTF-8 bytes, not Python Unicode characters.
"""
import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def bounded(value,limit,path):
 if not isinstance(value,str) or len(value.encode('utf-8'))>limit:
  raise ValueError(f'{path}: must be a string of at most {limit} UTF-8 bytes')
MIN_FIRMWARE='1.1.0-beta.5'  # framework v1.1.0-beta5 host/input protocol
def validate(core,files,settings):
 mf=core.get('min_firmware')
 if not isinstance(mf,str) or not re.fullmatch(r'\d+\.\d+(?:\.\d+)?(?:-[a-z]+\.?[1-9]\d*)?',mf):
  raise ValueError('min_firmware: required at the top level of core.json, e.g. '+MIN_FIRMWARE)
 if mf!=MIN_FIRMWARE:raise ValueError(f'min_firmware {mf!r}: framework pin needs {MIN_FIRMWARE}')
 if core['metadata'].get('description') is not None:bounded(core['metadata']['description'],256,'metadata.description')
 for name in ('id','name','author'):bounded(core['metadata'][name],32,'metadata.'+name)
 for name,limit in (('version',16),('url',64),('license',32)):
  if core['metadata'].get(name) is not None:bounded(core['metadata'][name],limit,'metadata.'+name)
 for bit in core['bitstreams']:
  bounded(bit['target'],16,'bitstreams.target');bounded(bit['filename'],32,'bitstreams.filename')
 if len(files['files'])>16:raise ValueError('At most 16 file slots')
 for f in files['files']:
  bounded(f['label'],16,'files.label')
  if f.get('filename') is not None:bounded(f['filename'],32,'files.filename')
  if len(f.get('extensions',[]))>4:raise ValueError('At most 4 extensions per file')
  for ext in f.get('extensions',[]):bounded(ext,8,'files.extensions')
 if len(settings['settings'])>16:raise ValueError('At most 16 settings')
 for setting in settings['settings']:
  if setting['type']=='list' and len(setting['items'])>8:raise ValueError('At most 8 list items')
  if int(setting['address'],16)%4 or int(setting['address'],16)>=0xF0000000:raise ValueError('settings.address must be aligned, below 0xF0000000')
 for f in files['files']:
  if sum(map(bool,(f.get('filename'),f.get('user_selected'),f.get('dependent_on_0'))))!=1:raise ValueError('files: exactly one of filename/user_selected/dependent_on_0')
  if int(f.get('address','0'),16)%4 or int(f.get('address','0'),16)>=0xF0000000:raise ValueError('files.address must be aligned, below 0xF0000000')
def check():
 validate(*(json.loads((ROOT/'metadata'/name).read_text()) for name in ('core.json','files.json','settings.json')))
 print('Firmware metadata bounds: PASS')
if __name__=='__main__':check()
