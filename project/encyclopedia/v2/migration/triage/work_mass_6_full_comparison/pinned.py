"""Reuse established source-field aliases for previously uncovered positions."""
from functools import lru_cache
import json
from pathlib import Path

from source_readback import PATHS, path_variants, RAW, META, substantive, comparable
import align
import common as c

ADDITIONAL=('repo_source_json','source_json_path','source_repo_path','texture_png_path','jar_relative_path')
DIGEST_KEYS={'git_blob_sha','git_blob_sha1','git_sha','source_sha','source_git_sha','sha','sha1',
             'sha256','source_sha256','file_sha256','png_sha256','png_sha','source_png_sha256',
             'model_sha','model_git_sha','model_git_sha1','leaf_sha','leaf_git_blob_sha1',
             'blockstate_sha','blockstate_source_sha','expected_sha','source_git_blob_sha',
             'expected_git_blob_sha','source_git_blob_sha1','original_git_blob_sha'}


class Readback:
    def __init__(self,resolver):
        self.resolver=resolver

    @lru_cache(maxsize=8192)
    def payload(self,path):
        return substantive(path,self.resolver.read(path)[2])

    def checks(self,document,row,fields):
        pins={v.lower() for k,v in row.items() if k.lower() in DIGEST_KEYS and isinstance(v,str) and align.HASH.fullmatch(v)}
        if not pins:
            return
        paths={p for key in (*PATHS,*ADDITIONAL) for p in path_variants(row.get(key),Path(document).parent)
               if p in self.resolver.pinned}
        hits=[p for p in paths if self.resolver.pinned[p][0] in pins or
              (any(len(v)==64 for v in pins) and self.resolver.read(p)[1] in pins)]
        if len(hits)!=1:
            return
        asset,=hits
        try:
            aliases,expected,body=self.payload(asset)
        except (OSError,ValueError,IndexError,TypeError):
            return
        fields=set(fields)
        def frame_condition():
            return any(row.get(k) not in ('',None) for k in ('frame','frame_index','region','uv_region','pixel_box','crop','mip_level'))
        if not asset.endswith('.png') or not frame_condition():
            recipes={f.lower():(metric,expected[metric]) for metric,labels in aliases.items() for f in labels if expected.get(metric) is not None}
        else:
            recipes={}
        if not frame_condition():
            recipes.update((f,('asset_bytes',self.resolver.pinned[asset][1])) for f in META['asset_bytes'])
        for field in sorted(fields):
            v=row.get(field)
            if field.lower() in recipes and v not in ('',None):
                metric,w=recipes[field.lower()]
                converted=comparable(v,w)
                if converted is not None:
                    comparison=('E' if align.literal(v,w) else 'V') if converted==w else 'D'
                    yield field,comparison,asset,c.js((metric,w))
            elif field in RAW and body is not None:
                if isinstance(v,str):
                    try:
                        v=json.loads(v)
                    except ValueError:
                        continue
                if isinstance(v,(dict,list)):
                    yield field,('V' if c.js(v)==c.js(body) else 'D'),asset,'JSON_ROOT'
