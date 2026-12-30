"""Extend existing normal configuration storage fixture to profile 1 (active initially).
All device/persistence/physical apply are stubbed as in original fixture.
"""
from profile_fixture import run_image, O, LAB, sha
import json, hashlib


def main():
    images={'stock':O.IMAGES['mouse'].path}
    images.update({f'W{v}':LAB.parent / f'W{v}-LAB' / f'W{v}.hex' for v in (204,205,206)})
    result={}; baseline=None
    for name,path in images.items():
        try:
            rows=run_image(path)
            if baseline is None: baseline=rows
            result[name]={'sha256':sha(path),'transactions':len(rows),'matches_stock':rows==baseline,'stub_call_totals':[sum(row[6][i] for row in rows) for i in range(3)],'data_sha256':hashlib.sha256(json.dumps(rows).encode()).hexdigest()}
        except Exception as ex:
            result[name]={'status':'FIXTURE_NOT_COMPLETE','exception_type':type(ex).__name__,'message':str(ex)[:300]}
    print(json.dumps({'scope':'virtual ordinary configuration storage and response, physical profile apply stubbed','results':result},indent=2))
    if not all(v.get('matches_stock') and v.get('transactions')==284 for v in result.values()): raise SystemExit(1)

if __name__=='__main__':main()


