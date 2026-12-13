# SPDX-License-Identifier: Apache-2.0
"""Exercise the actual installer with a mock fastboot and inert test assets across PowerShell 5.1 and 7."""
import hashlib, json, os, pathlib, shutil, subprocess, tempfile

root = pathlib.Path(__file__).resolve().parents[1]
if os.name != 'nt':
    raise SystemExit('Run installer regressions on Windows with PowerShell and .NET Framework.')

shells = []
ps51 = pathlib.Path(os.environ['WINDIR']) / 'System32/WindowsPowerShell/v1.0/powershell.exe'
if ps51.exists():
    shells.append(('powershell-5.1', str(ps51)))
pwsh7 = shutil.which('pwsh')
if pwsh7:
    shells.append(('pwsh-7', pwsh7))
if not shells:
    raise SystemExit('No PowerShell executable found.')

ROLES = ['boot', 'dtbo', 'vendor_boot', 'recovery', 'vbmeta', 'vbmeta_system']


def make_assets(base_dir: pathlib.Path, flavour: str, root_ota: bool = False):
    legacy_assets = []
    v2_files = []
    ota_rel = f'AviumUI-16.2.2-diting-{flavour}-user-mock.zip' if root_ota else f'{flavour}/rom.zip'
    entries = [('full-ota', ota_rel)] + [(role, f'{flavour}/{role}.img') for role in ROLES]
    for role, rel in entries:
        path = base_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = f'inert mock asset {flavour} {role} {rel}'.encode('utf-8')
        path.write_bytes(payload)
        size = len(payload)
        digest = hashlib.sha256(payload).hexdigest()
        legacy_assets.append({'flavour': flavour, 'path': rel, 'bytes': size, 'sha256': digest})
        v2_files.append({'file': rel, 'role': role, 'bytes': size, 'sha256': digest})
    return ota_rel, legacy_assets, v2_files


def make_v2_manifest(base_dir: pathlib.Path, flavours=('gms', 'vanilla')):
    variants = {}
    for fl in flavours:
        _, _, v2_files = make_assets(base_dir, fl, root_ota=True)
        variants[fl] = {
            'flavour': fl,
            'batch': 'batch67-20261212-attempt1',
            'files': v2_files,
        }
    return {
        'batch': 'batch67-20261212-attempt1',
        'known_limitations': [
            '仅在维护者 12T Pro 上验证，K50 至尊版仍待实机验收。',
            '中文 UTF-8 字符串校验：杜比视界、全局字体、双频 Wi-Fi。',
        ],
        'variants': variants,
    }


code = '''using System;using System.IO;class Mock {static int Main(string[] args){
if(args.Length==1&&args[0]=="--hold-pipe"){System.Threading.Thread.Sleep(9000);return 0;}
string log=Environment.GetEnvironmentVariable("REVIEW_MOCK_FASTBOOT_LOG");
string history=File.Exists(log)?File.ReadAllText(log):"";File.AppendAllText(log,String.Join("|",args)+"\\n");
if(args.Length<4||args[0]!="-s"||args[1]!="fixture-serial")return 1;
if(args[2]=="getvar") {string key=args[3];string value="";
if(Environment.GetEnvironmentVariable("REVIEW_MOCK_EMPTY")==key){Console.Error.WriteLine("(bootloader) "+key+": \\r\\nFinished. Total time: 0.001s");return 0;}
if(Environment.GetEnvironmentVariable("REVIEW_MOCK_HOLD")=="1"&&history.Length==0){
var child=new System.Diagnostics.ProcessStartInfo(System.Reflection.Assembly.GetExecutingAssembly().Location,"--hold-pipe");child.UseShellExecute=false;child.CreateNoWindow=true;System.Diagnostics.Process.Start(child);}
if(key=="product")value="diting";else if(key=="unlocked")value="yes";else if(key=="is-userspace")value="no";
else if(key=="current-slot")value=Environment.GetEnvironmentVariable("REVIEW_MOCK_SLOT_CHANGE")=="1"&&history.Contains("flash|dtbo_a|")?"b":"a";
else if(key.StartsWith("partition-size:"))value="0x100000";else if(key.StartsWith("partition-type:"))value="raw";else return 2;
Console.Error.WriteLine("(bootloader) "+key+": "+value);return 0;}
if(args[2]=="flash"||args[2]=="reboot") {Console.WriteLine("OKAY");return 0;}return 3;}}
'''

all_results = []
with tempfile.TemporaryDirectory(prefix='review-installer-') as directory:
    d = pathlib.Path(directory)
    shutil.copyfile(root / 'Install-Recovery.ps1', d / 'Install-Recovery.ps1')
    cs = d / 'Mock.cs'
    cs.write_text(code, encoding='utf-8')
    exe = d / 'mock-fastboot.exe'
    csc = pathlib.Path(os.environ['WINDIR']) / 'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    subprocess.run([str(csc), '/nologo', '/out:' + str(exe), str(cs)], check=True, capture_output=True)

    for shell_name, shell_exe in shells:
        shell_cases = []

        def run_case(case_name, flavour='gms', flash=False, drift=False, empty_var='', hold=False, manifest_arg=None):
            log = d / f'{shell_name}-{case_name}.log'
            if log.exists():
                log.unlink()
            env = os.environ.copy()
            env['REVIEW_MOCK_FASTBOOT_LOG'] = str(log)
            env['REVIEW_MOCK_SLOT_CHANGE'] = '1' if drift else '0'
            env['REVIEW_MOCK_EMPTY'] = empty_var
            env['REVIEW_MOCK_HOLD'] = '1' if hold else '0'
            args = [shell_exe, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(d / 'Install-Recovery.ps1'),
                    '-Serial', 'fixture-serial', '-Flavour', flavour, '-FastbootPath', str(exe)]
            if flash:
                args.append('-FlashRecovery')
            if manifest_arg is not None:
                args += ['-ManifestPath', manifest_arg]
            p = subprocess.run(args, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=25)
            rows = [line.split('|')[2:] for line in log.read_text(encoding='utf-8').splitlines()] if log.exists() else []
            writes = [row for row in rows if row[0] in ['flash', 'reboot', 'erase', 'format']]
            return p, log, writes

        # --- Legacy positive & fastboot controls ---
        ota_rel, legacy_assets, _ = make_assets(d, 'gms', root_ota=False)
        for name, flash, drift in [
            ('legacy-read-only', False, False),
            ('legacy-flash', True, False),
            ('slot-drift', True, True),
            ('nested-assets', False, False),
            ('explicit-media-manifest', False, False),
            ('empty-variable', True, False),
            ('inherited-pipe', True, False),
        ]:
            _, legacy_assets, _ = make_assets(d, 'gms', root_ota=False)
            if name == 'nested-assets':
                (d / 'MANIFEST.json').write_text(json.dumps({'candidates': [{'flavour': 'gms', 'file': ota_rel, 'assets': legacy_assets}]}), encoding='utf-8')
            else:
                (d / 'MANIFEST.json').write_text(json.dumps({'candidates': [{'flavour': 'gms', 'file': ota_rel}], 'assets': legacy_assets}), encoding='utf-8')
            manifest_arg = None
            if name == 'explicit-media-manifest':
                (d / 'CANDIDATES.json').write_text(json.dumps({'candidates': [{'flavour': 'gms', 'file': ota_rel, 'assets': legacy_assets}]}), encoding='utf-8')
                (d / 'MANIFEST.json').write_text('{}', encoding='utf-8')
                manifest_arg = 'CANDIDATES.json'
            p, log, writes = run_case(
                name, flavour='gms', flash=flash, drift=drift,
                empty_var='product' if name == 'empty-variable' else '',
                hold=(name == 'inherited-pipe'),
                manifest_arg=manifest_arg,
            )
            if name in ('empty-variable', 'inherited-pipe'):
                expected = 'Cannot parse Fastboot variable: product' if name == 'empty-variable' else 'Fastboot output timed out'
                assert p.returncode != 0 and expected in p.stderr and not writes, p.stdout + p.stderr
            elif not flash:
                assert p.returncode == 0 and writes == [] and log.exists(), p.stdout + p.stderr
            elif not drift:
                assert p.returncode == 0 and [x[1] for x in writes if x[0] == 'flash'] == [n + '_a' for n in ROLES], p.stdout + p.stderr
                assert writes[-1] == ['reboot', 'recovery'] and len(writes) == 7, p.stdout + p.stderr
            else:
                assert p.returncode != 0 and [x[1] for x in writes] == ['boot_a', 'dtbo_a'], p.stdout + p.stderr
            shell_cases.append({'case': name, 'passed': True})

        # --- v2 UTF-8 (no BOM and with BOM), GMS and Vanilla, read-only & flash ---
        v2_obj = make_v2_manifest(d)
        v2_json = json.dumps(v2_obj, ensure_ascii=False, indent=2)

        for name, fl, bom, flash in [
            ('v2-utf8-nobom-gms-readonly', 'gms', False, False),
            ('v2-utf8-nobom-vanilla-readonly', 'vanilla', False, False),
            ('v2-utf8-bom-gms-readonly', 'gms', True, False),
            ('v2-utf8-nobom-gms-flash', 'gms', False, True),
        ]:
            enc = 'utf-8-sig' if bom else 'utf-8'
            (d / 'MANIFEST.json').write_text(v2_json, encoding=enc)
            p, log, writes = run_case(name, flavour=fl, flash=flash)
            assert p.returncode == 0 and log.exists(), f'{shell_name} {name}: {p.stdout}\n{p.stderr}'
            if not flash:
                assert writes == [] and f'Verified {fl} assets' in p.stdout, p.stdout + p.stderr
            else:
                assert [x[1] for x in writes if x[0] == 'flash'] == [n + '_a' for n in ROLES] and writes[-1] == ['reboot', 'recovery'], p.stdout + p.stderr
            shell_cases.append({'case': name, 'passed': True})

        # --- Negative controls (must fail before invoking fastboot) ---
        def expect_fail(case_name, manifest_data, expected_substr, flavour='gms', mutator=None):
            make_v2_manifest(d)
            (d / 'MANIFEST.json').write_text(json.dumps(manifest_data, ensure_ascii=False), encoding='utf-8')
            if mutator:
                mutator()
            p, log, writes = run_case(case_name, flavour=flavour, flash=False)
            assert p.returncode != 0, f'{shell_name} {case_name}: unexpectedly passed\n{p.stdout}'
            assert expected_substr in (p.stderr + p.stdout), f'{shell_name} {case_name}: expected {expected_substr!r}, got:\n{p.stderr}\n{p.stdout}'
            assert not log.exists() and not writes, f'{shell_name} {case_name}: fastboot was invoked'
            shell_cases.append({'case': case_name, 'passed': True})

        # 1. Missing asset
        expect_fail('missing-asset', make_v2_manifest(d), 'Missing required asset: gms/boot.img',
                    mutator=lambda: (d / 'gms/boot.img').unlink())

        # 2. Int64 (> 2 GiB) byte count accepted as valid integer type, fails on actual file length mismatch (not type crash)
        m_int64 = make_v2_manifest(d)
        m_int64['variants']['gms']['files'][0]['bytes'] = 3077089136
        expect_fail('int64-ota-size-type-accepted', m_int64, 'Asset size/hash mismatch:')

        # 3. Duplicate full-ota
        m_dup_ota = make_v2_manifest(d)
        m_dup_ota['variants']['gms']['files'].append(dict(m_dup_ota['variants']['gms']['files'][0]))
        expect_fail('v2-duplicate-full-ota', m_dup_ota, 'Missing or invalid full OTA')

        # 4. Missing full-ota
        m_no_ota = make_v2_manifest(d)
        m_no_ota['variants']['gms']['files'] = [f for f in m_no_ota['variants']['gms']['files'] if f['role'] != 'full-ota']
        expect_fail('v2-missing-full-ota', m_no_ota, 'Missing or invalid full OTA')

        # 5. Duplicate image role
        m_dup_role = make_v2_manifest(d)
        m_dup_role['variants']['gms']['files'] = [
            dict(f, role='boot') if f['role'] == 'dtbo' else f for f in m_dup_role['variants']['gms']['files']
        ]
        expect_fail('v2-duplicate-image-role', m_dup_role, 'Invalid image role: boot')

        # 6. Swapped image role/path
        m_swap = make_v2_manifest(d)
        for f in m_swap['variants']['gms']['files']:
            if f['role'] == 'boot':
                f['file'] = 'gms/dtbo.img'
            elif f['role'] == 'dtbo':
                f['file'] = 'gms/boot.img'
        expect_fail('v2-swapped-role-path', m_swap, 'Invalid image role: boot')

        # 7. Cross-flavour substitution
        m_cross = make_v2_manifest(d)
        m_cross['variants']['gms']['files'][0]['file'] = 'vanilla/AviumUI-mock.zip'
        expect_fail('v2-cross-flavour-ota', m_cross, 'Invalid full OTA path')

        # 8. Invalid size (negative / non-integer)
        m_bad_size = make_v2_manifest(d)
        m_bad_size['variants']['gms']['files'][0]['bytes'] = -1
        expect_fail('v2-negative-size', m_bad_size, 'Invalid asset size:')

        # 9. Invalid SHA-256 format
        m_bad_sha = make_v2_manifest(d)
        m_bad_sha['variants']['gms']['files'][0]['sha256'] = 'NOT_A_VALID_SHA'
        expect_fail('v2-invalid-sha256', m_bad_sha, 'Invalid asset sha256:')

        # 10. Path traversal in OTA
        m_trav = make_v2_manifest(d)
        m_trav['variants']['gms']['files'][0]['file'] = '../escape.zip'
        expect_fail('v2-traversal-ota', m_trav, 'Invalid full OTA path')

        # 11. Rooted path in OTA
        m_root = make_v2_manifest(d)
        m_root['variants']['gms']['files'][0]['file'] = 'C:\\temp\\escape.zip'
        expect_fail('v2-rooted-ota', m_root, 'Invalid full OTA path')

        # 12. Malformed v2 with valid-looking legacy fallback must NOT silently fall back
        _, legacy_assets, _ = make_assets(d, 'gms', root_ota=False)
        m_hybrid = {
            'variants': {'vanilla': make_v2_manifest(d)['variants']['vanilla']},
            'candidates': [{'flavour': 'gms', 'file': 'gms/rom.zip'}],
            'assets': legacy_assets,
        }
        expect_fail('v2-no-silent-legacy-fallback', m_hybrid, 'Missing matching candidate')

        all_results.append({'shell': shell_name, 'executable': shell_exe, 'cases': shell_cases, 'count': len(shell_cases)})

print(json.dumps({'passed': True, 'real_phone_used': False, 'shells': all_results}, indent=2))
