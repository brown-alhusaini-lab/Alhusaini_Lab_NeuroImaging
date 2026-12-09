import numpy as np
import os

NUCLEI = ['AV', 'VA', 'VLa', 'VLP', 'VPL', 'Pul', 'CM', 'MD-Pf']
THAL_START = {1: (69, 83), 2: (115, 129), 3: (220, 234)}  # first left/right label, verified in sub-c100
EXPECTED = {1: 96, 2: 142, 3: 247}

def thal_rows(scale):
    l0, r0 = THAL_START[scale]
    rows = {f'Left-{n}': l0 + i - 1 for i, n in enumerate(NUCLEI)}   # matrix row = label - 1
    rows.update({f'Right-{n}': r0 + i - 1 for i, n in enumerate(NUCLEI)})
    return rows

# Usage: python3 5_qc_connectome.py <subject_id>
overall_pass = True

with open(os.path.expanduser('~/subjid.txt'), 'r') as f:
    for line in f:
        subjid = line.strip()
        base = f'/oscar/data/salhusai/DIPARK/thalamo_project/subjects/{subjid}/thomas'

        connectome_types = ['sift2', 'sift2_scaled', 'fa']

       
        print(f'Subject: {subjid}')
        for scale in [1, 2, 3]:
            print(f'\n{"="*40}')
            print(f'Scale {scale}')
            print(f'{"="*40}')

            for ctype in connectome_types:
                path = f'{base}/{subjid}_scale-{scale}_connectome_{ctype}_t1space.csv'
                print(f'\n  [{ctype}]')

                # Check file exists
                if not os.path.exists(path):
                    print(f'    FAIL — file not found')
                    overall_pass = False
                    continue

                # Check file is not empty
                if os.path.getsize(path) == 0:
                    print(f'    FAIL — file is empty')
                    overall_pass = False
                    continue

                m = np.loadtxt(path, delimiter=',')
                rows = thal_rows(scale)
                thal = m[list(rows.values()), :]

                # Run checks
                checks = {
                    'Shape correct':        m.shape == (EXPECTED[scale], EXPECTED[scale]),
                    'Symmetric':            np.allclose(m, m.T),
                    'Has non-zero entries': np.count_nonzero(m) > 0,
                    'No NaN values':        not np.isnan(m).any(),
                    'No negative values':   (m >= 0).all(),
                    'Thalamic nodes connected': np.count_nonzero(thal) > 0,
                }

                for check, result in checks.items():
                    status = 'PASS' if result else 'FAIL'
                    if not result:
                        overall_pass = False
                    print(f'    {status} — {check}')

                # Summary stats
                print(f'    ---- stats ----')
                print(f'    Shape:             {m.shape}')
                print(f'    Non-zero entries:  {np.count_nonzero(m)}')
                print(f'    Max value:         {m.max():.2f}')
                print(f'    Min non-zero:      {m[m > 0].min():.4f}' if np.count_nonzero(m) else '    Min non-zero:      n/a')
                print(f'    Thalamic non-zero: {np.count_nonzero(thal)}')
                print(f'    Thalamic max:      {thal.max():.2f}')
                empty = [name for name, r in rows.items() if m[r].sum() == 0]
                print(f'    Empty nuclei:      {empty if empty else "none"}')

print(f'\n{"="*40}')
print(f'Overall: {"PASS" if overall_pass else "FAIL — check above"}')
print(f'{"="*40}\n')
