from datetime import date

from hangar import reentries

SATCAT = """OBJECT_NAME,OBJECT_TYPE,LAUNCH_DATE,DECAY_DATE
STARLINK-1,PAY,2024-01-10,2025-06-01
STARLINK-2,PAY,2024-01-10,2026-11-30
STARLINK-3,PAY,2026-11-13,
STARLINK-1 DEB,DEB,2024-01-10,2026-12-01
KUIPER-1,PAY,2026-12-01,
"""


def test_counts_starlink_payloads_only():
    out = reentries.build(SATCAT, date(2026, 12, 7))
    assert (out["launched"], out["reentered"]) == (3, 2)
    assert (out["recent_launched"], out["recent_reentered"]) == (1, 1)
    assert out["last_launch"] == "2026-11-13"
    assert out["years"] == [2024, 2025, 2026]
    assert out["cumulative"] == [0, 1, 2]
