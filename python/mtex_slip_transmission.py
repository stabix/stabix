"""Slip transmission and m-prime boundary map with MTEX for Python.

Uses the MTEX Python package (mtex 1.0.0, Python >= 3.12) on the titanium EBSD
example that ships with MTEX. It follows the MTEX "Slip Transmission" page:
https://mtex-toolbox.github.io/SlipTransmission_py.html

Run from the repository root:
    python -m pip install -r python/requirements-mtex.txt
    python python/mtex_slip_transmission.py --output mtex_slip_transmission.png
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
from mtex import *


def slip_transmission_mprime(ebsd):
    """Return the grains, indexed boundary segments and m-prime per segment."""
    grains = smoothBoundary(calcGrains(ebsd))
    gB = grains.boundary['indexed']

    # Basal systems with both shear senses; one signed system is picked per grain.
    sSBasal = slipSystem.basal(ebsd.CS).symmetrise()
    SFDirection = sSBasal.SchmidFactor(inv(grains.meanOrientation) * xvector)
    idActive = SFDirection.argmax(axis=1)
    sSGrain = grains.meanOrientation * sSBasal[idActive]

    boundaryGrainInd = grains.id2ind(gB.grainId)
    mPBoundary = mPrime(sSGrain[boundaryGrainInd[:, 0]], sSGrain[boundaryGrainInd[:, 1]])
    return grains, gB, mPBoundary


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--output', help='save the boundary map to this image file')
    parser.add_argument('--no-show', action='store_true', help='do not open a window')
    args = parser.parse_args()

    ebsd = mtexdata('titanium')
    grains, gB, mPBoundary = slip_transmission_mprime(ebsd)

    stats = np.array([np.min(mPBoundary), np.median(mPBoundary), np.max(mPBoundary)])
    print(f'grains: {len(grains)}, boundary segments: {len(mPBoundary)}')
    print(f'm-prime min/median/max: {stats[0]:.4f} / {stats[1]:.4f} / {stats[2]:.4f}')

    plot(grains, faceColor=0.8 * np.ones(3), figSize='large')
    hold(True)
    plot(gB, mPBoundary, lineWidth=3)
    mtexColorbar()
    hold(False)

    if args.output:
        plt.gcf().savefig(args.output, dpi=150, bbox_inches='tight')
    if not args.no_show:
        plt.show()


if __name__ == '__main__':
    main()
