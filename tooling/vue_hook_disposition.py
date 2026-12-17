"""Exact owner-approved disabled publication hooks; no execution permission."""
from dataclasses import dataclass
from datetime import datetime, timezone

ROOT = 'tooling/vue-typecheck'
MANIFEST_SHA256 = 'f55420f9f1bbbade6e3102213b12555874132401b3f1f0af5dc87ec92966bd2b'
LOCK_SHA256 = 'f0e61d8d2eb23fa881364e37940add0eba9310db36612c05080be033e9f33a34'
PROFILE = 'stable-runtime-caret-peers-v1'
APPROVED_AT = datetime(2026, 12, 17, 16, 14, 51, tzinfo=timezone.utc)
EXPIRES_AT = datetime(2026, 12, 24, 13, 33, 20, tzinfo=timezone.utc)
APPROVAL = {
    'pr': 79, 'owner': 'levibroeksma',
    'head': '012c7167190778f115d9dee6fbddd0fb4d9c213c',
    'merge': '216d2b4bd5f8548876157042e59542765bef73c5',
    'approved_at': APPROVED_AT.isoformat(),
}
RULES = {
    ('csstype', '3.2.4'): {
        'source': 'https://registry.npmjs.org/csstype/-/csstype-3.2.4.tgz',
        'integrity': 'sha512-PoKaoPzQapnEoqUSnHx1u6W6ku8CVEgKsnpmmzU3m1nwkidpPBQ8V/Zq2+bWNrsOKoKLwTGdbx6xF7BXP1zLVQ==',
        'hook_sha256': {'prepublish': 'c32e050b1a0fb2efe26c8a60c409c77e020d1c5b59ad4875331b83d9fccb6f0b'},
    },
    ('vscode-uri', '3.0.8'): {
        'source': 'https://registry.npmjs.org/vscode-uri/-/vscode-uri-3.0.8.tgz',
        'integrity': 'sha512-AyFQ0EVmsOZOlAnxoFOGOq1SQDWAB7C6aqMGS23svWAllfOaxbuFvcT8D1i8z3Gyn8fraVeZNNmN6e9bxxXkKw==',
        'hook_sha256': {'prepublish': '3b21d7418ecb202247acdb1480fdaba36c17f86911ca08dd70da4e7599d72ad3'},
    },
}


@dataclass(frozen=True)
class PackageContext:
    path: str
    manifest_sha256: str
    lock_sha256: str
    profile: str
    location: str
    source: str
    integrity: str


def eligible(ecosystem, package, version, contexts, now):
    """Every selected graph/location must match; time bounds are inclusive/exclusive."""
    rule = RULES.get((package, version))
    if (ecosystem != 'npm' or rule is None or type(contexts) not in (list, tuple) or not contexts
            or not isinstance(now, datetime) or now.tzinfo is None
            or now.utcoffset() is None or not APPROVED_AT <= now < EXPIRES_AT):
        return False
    expected = PackageContext(ROOT, MANIFEST_SHA256, LOCK_SHA256, PROFILE,
                              'node_modules/' + package, rule['source'], rule['integrity'])
    return all(isinstance(context, PackageContext) and context == expected for context in contexts)


def disposition(package, version, contexts, capabilities, now):
    """Finding disposition only; callers still qualify tools and the full gate fresh."""
    if not eligible('npm', package, version, contexts, now) or type(capabilities) is not dict:
        return None
    rule = RULES[(package, version)]
    if (capabilities.get('install_hooks') != ['prepublish']
            or capabilities.get('gypfile') is not False or capabilities.get('has_bin') is not False
            or any(capabilities.get(key) != rule[key] for key in ('source', 'integrity', 'hook_sha256'))):
        return None
    return {'status': 'accepted-disabled-prepublish', 'approval': dict(APPROVAL),
            'expires_at': EXPIRES_AT.isoformat(), 'mode': 'offline-ignore-scripts-no-bin-links'}
