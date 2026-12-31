"""Twister's gust (Prophecy Druidic dru8). Curator 2026-12-27 18:40: "make a new wind effect for Twister as it just looks
like Tornado at the moment. have it be a swirling twist of wind instead of the Tornado cone".

Builds 1-2 shrank Aero's TornadoHazard.nif (the Tornado's funnel) to a tenth; this build draws the twist itself, from
scratch (_windfx.blank_nif): OUTER ribbons of wind (the hand art's streak texture) wound up a vertical axis, narrow at the
foot and opening out at the top, and finer INNER ribbons turning faster inside them; every ribbon's texture races along it
under a lone U-offset controller, so the twist spins as the gust travels. The gust is a Cone projectile (tools/01), so the
mesh moves upright along +Y.

Writes meshes\\Zenderal\\Prophecy\\TornadoGust.nif into Patch Collection (not committed; the PROJ in tools/01 names it).

Usage: python 17-build-tornado-gust-mesh.py"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); import _windfx as fx  # noqa: E402

OUT = r'E:\Zenderal\mods\Zenderal - Patch Collection\meshes\Zenderal\Prophecy\TornadoGust.nif'
LENGTH = 120.0        # along +Y, the flight
# (count, foot radius, top radius, turns, width, seconds a texture length, emissive rgb, alpha, multiple)
# 19:50 (curator: "instead of a cone of swirls, make it a swirling projectile with a windy centre"): three nests of ribbons
# wound round the flight axis, barrel-shaped (bulge), the core bright and fast: (count, radius, bulge, turns, width, period, rgb, alpha, multiple)
OUTER = (8, 22.0, 26.0, 1.4, 10.0, 0.40, (0.82, 0.86, 0.92), 0.80, 1.4)
MID = (6, 12.0, 14.0, 2.2, 6.0, 0.30, (0.88, 0.90, 0.95), 0.70, 1.6)
CORE = (5, 3.0, 6.0, 3.5, 5.0, 0.20, (0.95, 0.97, 1.00), 0.90, 2.2)


def main():
    n = fx.blank_nif('ZP_TwisterGust')
    shapes = []
    for tag, (count, r, bulge, turns, width, period, rgb, alpha, mult) in (('Outer', OUTER), ('Mid', MID), ('Core', CORE)):
        for k in range(count):
            geom = fx.helix('y', r, r, 0.0, LENGTH, turns, width, phase=2 * math.pi * k / count, row=k % 4, urep=2.0, bulge=bulge)
            shapes.append(fx.add_fx_shape(n, f'ZP_Twist{tag}{k}', geom, fx.WIND_TEX, rgb, alpha, mult, scroll=(fx.U_OFFSET, -period)))
    fx.attach(n, n.roots[0], shapes)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    data = n.tobytes()
    open(OUT, 'wb').write(data)
    back = fx.nifse.Nif(data)
    kids = fx.nifse.node_children(back.blocks[back.roots[0]])[1]
    assert len(kids) == OUTER[0] + MID[0] + CORE[0] and all(back.btype(k) == 'BSTriShape' for k in kids), kids
    assert len(back.find('BSEffectShaderPropertyFloatController')) == len(kids)
    print(f'wrote {OUT} ({len(data)} bytes): {OUTER[0]} outer + {MID[0]} mid + {CORE[0]} core ribbons, {LENGTH:.0f} long, widest radius {OUTER[1] + OUTER[2]:.0f}')


if __name__ == '__main__':
    main()
