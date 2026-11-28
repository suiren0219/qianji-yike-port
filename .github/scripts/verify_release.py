import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET
import zipfile


BLOCKED_PERMISSIONS = {
    'android.permission.INTERNET',
    'android.permission.ACCESS_NETWORK_STATE',
    'android.permission.ACCESS_WIFI_STATE',
    'android.permission.RECORD_AUDIO',
    'android.permission.MANAGE_EXTERNAL_STORAGE',
    'android.permission.WRITE_MEDIA_STORAGE',
    'android.permission.WRITE_SETTINGS',
    'android.permission.MODIFY_AUDIO_SETTINGS',
    'android.permission.READ_MEDIA_AUDIO',
    'android.permission.READ_MEDIA_VIDEO',
    'android.permission.FOREGROUND_SERVICE',
}
EXPECTED_SIGNER_SHA256 = '241fed3ccbc3545da2269320d173026f0700db581acf8af16eb6fbee95cbaf11'
SOURCE_COMMITS = {
    'common': 'eccb11e5c43b9bdba4178d863bde77be28cf3d0f',
    'adapter': '88892bd5eaa6ed27ca4f833e807c10fb9d96a5a2',
}
BLOCKED_CLASSES = (
    b'com/xiaojinzi/tally/module/user/module/login/',
    b'com/xiaojinzi/tally/module/user/module/my/',
    b'com/xiaojinzi/tally/module/user/module/user_info/',
    b'com/xiaojinzi/tally/module/user/module/vip_buy/',
    b'com/xiaojinzi/tally/module/user/module/vip_expire_remind/',
    b'com/xiaojinzi/tally/module/user/module/bind_phone/',
    b'com/xiaojinzi/tally/module/user/module/log_off_confirm/',
    b'com/xiaojinzi/tally/module/core/module/ai_bill_',
    b'com/xiaojinzi/tally/module/core/module/book_member/',
    b'com/xiaojinzi/tally/module/core/module/book_invite/',
    b'com/xiaojinzi/tally/module/core/module/bill_cycle/',
    b'com/xiaojinzi/tally/module/core/module/sync_log/',
    b'com/alipay/',
    b'com/tencent/mm/opensdk/',
    b'com/alibaba/sdk/android/oss/',
)


def output(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True, encoding='utf-8').stdout


def build_tool(directory, name):
    for suffix in ('', '.exe', '.bat'):
        candidate = directory / (name + suffix)
        if candidate.is_file():
            return str(candidate)
    raise SystemExit('Missing Android build tool: ' + name)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--apk', required=True, type=Path)
    parser.add_argument('--build-tools', required=True, type=Path)
    parser.add_argument('--repository', required=True, type=Path)
    parser.add_argument('--abi', required=True)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    repository = args.repository.resolve()
    common = repository / 'common'
    if not common.is_dir() or not (repository / 'opensource/app').is_dir():
        raise SystemExit('Expected common/ and opensource/app/ in the repository')
    if not re.fullmatch(r'[a-zA-Z0-9_-]+', args.abi):
        raise SystemExit('Invalid ABI name')
    expected_abis = {args.abi}
    apk = args.apk
    aapt2 = build_tool(args.build_tools.resolve(), 'aapt2')
    badging = output(aapt2, 'dump', 'badging', str(apk))
    package = re.search(r"^package: name='([^']+)' versionCode='([^']+)' versionName='([^']+)'", badging, re.M)
    if not package or package.groups() != ('suiren.qianji', '1040100', '1.4.1'):
        raise SystemExit('Unexpected APK package or version')
    permissions = output(aapt2, 'dump', 'permissions', str(apk))
    permission_names = set(re.findall(r"uses-permission(?:-sdk-\d+)?: name='([^']+)'", permissions))
    blocked = sorted(BLOCKED_PERMISSIONS & permission_names)
    if blocked:
        raise SystemExit('Blocked permissions: ' + ', '.join(blocked))
    signature = output(build_tool(args.build_tools.resolve(), 'apksigner'), 'verify', '--verbose', '--print-certs', str(apk))
    for scheme in ('v2', 'v3'):
        if not re.search(r'Verified using ' + scheme + r' scheme[^\r\n]*: true', signature):
            raise SystemExit('Missing verified APK signature scheme ' + scheme)
    certificate = re.search(r'Signer #1 certificate SHA-256 digest: ([0-9a-fA-F]+)', signature)
    if not certificate or certificate.group(1).lower() != EXPECTED_SIGNER_SHA256:
        raise SystemExit('APK signer differs from the expected release certificate')
    with zipfile.ZipFile(apk) as archive:
        if archive.testzip() is not None:
            raise SystemExit('APK ZIP CRC check failed')
        abis = sorted({name.split('/')[1] for name in archive.namelist() if name.startswith('lib/') and name.endswith('.so')})
        if not abis or set(abis) != expected_abis:
            raise SystemExit('Unexpected APK ABIs: ' + repr(abis))
        residuals = []
        for name in archive.namelist():
            if name.endswith('.dex'):
                data = archive.read(name)
                residuals.extend(prefix.decode() for prefix in BLOCKED_CLASSES if prefix in data)
        if residuals:
            raise SystemExit('Removed module or SDK class prefixes remain: ' + repr(residuals))
    suites = {}
    for module in ('module-qianji', 'module-widget'):
        files = list((common / module / 'build/test-results/testDebugUnitTest').glob('TEST-*.xml'))
        counts = dict.fromkeys(('tests', 'failures', 'errors', 'skipped'), 0)
        if not files:
            raise SystemExit('Missing test results for ' + module)
        for file in files:
            root = ET.parse(file).getroot()
            for key in counts:
                counts[key] += int(root.attrib.get(key, 0))
        if counts['tests'] == 0 or counts['failures'] or counts['errors'] or counts['skipped']:
            raise SystemExit('Test validation failed for ' + module + ': ' + repr(counts))
        suites[module] = counts
    with apk.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    report = {
        'package': package.group(1),
        'version_code': int(package.group(2)),
        'version': package.group(3),
        'requested_abi': args.abi,
        'native_abis': abis,
        'apk_bytes': apk.stat().st_size,
        'apk_sha256': digest,
        'signer_certificate_sha256': certificate.group(1).lower(),
        'signature_v2': True,
        'signature_v3': True,
        'zip_crc': 'PASS',
        'blocked_permissions': blocked,
        'removed_account_sdk_class_residuals': residuals,
        'tests': suites,
        'repository_commit': output('git', '-C', str(repository), 'rev-parse', 'HEAD').strip(),
        'repository_dirty': bool(output('git', '-C', str(repository), 'status', '--porcelain')),
        'source_commits': SOURCE_COMMITS,
    }
    args.output.mkdir(parents=True, exist_ok=True)
    destination = args.output / ('xiaoya-1.4.1-' + args.abi + '.apk')
    destination.write_bytes(apk.read_bytes())
    (args.output / 'SHA256SUMS').write_text(digest + '  ' + destination.name + '\n', encoding='utf-8')
    (args.output / 'build-info.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
