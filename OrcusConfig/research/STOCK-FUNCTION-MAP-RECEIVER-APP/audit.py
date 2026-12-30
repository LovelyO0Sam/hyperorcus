"""Crystal receiver CPUAPP ordinary role evidence: build records and known normal CPURAD evidence.

Read only known stock/generated image hashes and existing local JSON metadata.
Do not disassemble CPUAPP, decode any payload, inspect a container, access a device,
or run a firmware build.
"""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
APP='d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1'
RAD='3c78ed550e27544dda29ad9ac573768f2088fd6fc899fa7114a72496266bf4d3'
BASE=ROOT/'bin/source/firmware/ORCUS/receiver'
BUILD=ROOT/'bin/source/build/orcus/super'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text('utf-8-sig'))
def path(p):return p.relative_to(ROOT).as_posix()
def read_record(p,kind,label):
    j=load(p)
    d=j['artifacts'] if kind in ('build','diagnostic_release') else j['firmware']
    a=d['receiver_cpuapp'];r=d['receiver_cpurad']
    assert a['sha256']==APP and r['sha256']!=RAD
    if kind=='diagnostic_release':
        assert j['receiver_cpuapp_changed'] is False
    else:
        assert a['changed_bytes']==0 and a['stock_sha256']==APP
        if kind=='build':assert j['verification']['receiver_cpuapp']['stock_unchanged'] is True
    return dict(label=label,kind=kind,record=path(p),record_sha256=sha(p),
         cpuapp_sha256=a['sha256'],cpurad_sha256=r['sha256'],
         cpuapp_reported_unchanged=True,record_only=True)
def main():
    stock_app=BASE/'DM198_8K_Dongle_54H20_capuapp_code_v0.0.1.9_20261018.hex'
    stock_rad=BASE/'DM198_8K_Dongle_54H20_capurad_code_v0.0.1.9_20261018.hex'
    built_app=BUILD/'CRYSTAL_8K_CPUAPP_STOCK_0.0.1.9.hex'
    built_rad=BUILD/'CRYSTAL_8K_CPURAD_PREVIEW_0.0.1.9.hex'
    assert sha(stock_app)==sha(built_app)==APP
    assert stock_app.stat().st_size==built_app.stat().st_size==121267
    assert stock_app.read_bytes()==built_app.read_bytes()
    assert sha(stock_rad)==RAD
    rows=[read_record(BUILD/f'ORCUS_0.0.1.9_ZERO-beta{i}.json','build',f'beta{i} build')for i in range(1,11)]
    rows.append(read_record(ROOT/'release/beta10/installers.json','release','beta10 release'))
    rows.append(read_record(ROOT/'release/LOW-LATENCY-R4/R4-manifest.json','release','R4 release'))
    for v in ('W81-R31','W86-R36','W87-R37','W88-R38'):
        rows.append(read_record(ROOT/f'release/{v}-DIAGNOSTIC/manifest.json','diagnostic_release',f'{v} release'))
    assert sha(built_rad)==rows[9]['cpurad_sha256']==rows[10]['cpurad_sha256']
    retry=ROOT/'research/RECEIVER-VERSION-CHECK/retry-evidence.json'
    prior=load(retry)
    assert prior['stock_sha256']==RAD and prior['model_only'] and not prior['physical_tested']
    assert prior['scope']=='ordinary software submit, allocation/enqueue/free explicit fixtures'
    inventory=ROOT/'research/STOCK-IMAGE-COVERAGE/inventory.json'
    iv=load(inventory)
    app=[r for r in iv['images']if r['role']=='receiver_cpuapp']
    assert len(app)==1 and app[0]['sha256']==APP and app[0]['defined_record_bytes']==43056
    documented=[
      dict(role='ordinary USB HID report submission and completion',known='receiver CPURAD identified normal software submit path',
           evidence='RECEIVER-VERSION-CHECK/README.md:30-42 and retry-evidence.json',cpuapp_entry=None,
           cpuapp_conclusion='Unknown whether separate USB/UI handling exists; CPURAD path positive evidence does not exclude another path'),
      dict(role='software SOF and radio/USB report timing',known='receiver CPURAD ordinary timing code and historical R30 diagnostics',
           evidence='R30-USB-SERVICE-PHASE-LAB/README.md; LIVE-RESULTS.md',cpuapp_entry=None,
           cpuapp_conclusion='No proved CPUAPP report-time producer/consumer'),
      dict(role='ordinary host settings/status UI',known='LAMZU public driver exposes mouse settings; existing W140 host tool limited to confirmed wired mouse; receiver identity/readback is host-visible',
           evidence='https://lamzu.com/pages/crystalwirelessdownload; research/W140-LAB/README.md; release/USB-LINK-AUDIT/README.md',
           cpuapp_entry=None,cpuapp_conclusion='No CPUAPP-specific user setting dispatcher or UI state proved'),
      dict(role='on-device LED/display state',known='No confirmed Crystal CPUAPP ordinary LED/display ownership in scoped evidence',
           evidence='Selected local normal build records and existing functional maps lack a confirmed CPUAPP ordinary entry',
           cpuapp_entry=None,cpuapp_conclusion='Unknown whether this core controls LED/display, board feature itself not assigned'),
      dict(role='ordinary power/idle/suspend/resume',known='Platform supports distinct cores and normal power states; no receiver CPUAPP ordinary application lifecycle entry proved here',
           evidence='https://www.nordicsemi.com/Products/nRF54H20; existing normal receiver records',
           cpuapp_entry=None,cpuapp_conclusion='Unknown; no assumption about sleep authority or wake timing'),
      dict(role='ordinary runtime image presence',known='A separate CPUAPP stock image is present and kept byte-identical in the sampled builds/releases',
           evidence='Direct local equality and manifest audit',cpuapp_entry=None,
           cpuapp_conclusion='Positive file lineage, not code-level function/ownership evidence'),
    ]
    out=dict(scope='receiver CPUAPP legitimate ordinary-function ownership gap and build lineage',
        stock_cpuapp=dict(path=path(stock_app),sha256=APP,file_bytes=121267,record_defined_bytes=43056),
        direct_generated_copy=dict(path=path(built_app),same_bytes=True,sha256=sha(built_app)),
        direct_generated_cpurad=dict(path=path(built_rad),sha256=sha(built_rad),original_sha256=RAD,
            matches_beta10_record=True),
        manifests=rows,metrics=dict(records_checked=len(rows),distinct_labels=len({r['label']for r in rows}),
          distinct_reported_cpurad_digests=len({r['cpurad_sha256']for r in rows}),cpuapp_digests=1,
          proved_cpuapp_normal_function_entries=0),
        ordinary_cpurad_prior_evidence=dict(path=path(retry),sha256=sha(retry),case_count=len(prior['cases']),
           model_only=prior['model_only'],physical_tested=prior['physical_tested'],scope=prior['scope']),
        cpuapp_function_catalogue=[],ordinary_role_matrix=documented,
        conclusion='Known receiver CPURAD has an ordinary USB software path and CPUAPP file is preserved. CPUAPP itself is not shown to own independent USB/UI; neither exclusive auxiliary role nor absence of USB is proved.',
        no_cpuapp_instruction_scan=True,no_exe_container_content_access=True,no_device_io=True,no_firmware_output=True)
    print(json.dumps(out,indent=2,ensure_ascii=True))
if __name__=='__main__':main()
