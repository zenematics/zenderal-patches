"""Where each Prophecy armor set is laid out (curator's pick of the cells, 2026-11-19: "My picks"; the pieces laid out,
not in a chest). One interior cell per set; `anchor` is the ref the pieces gather round (the cell's main loot chest
or the table the set lies on); `surfaces` are tables near it the pieces go on first, the floor round the anchor
takes the rest. Read by 00-scan-cells.py and 02-place-sets.py."""

PLACES = {
    'LightbornPenitent': dict(cell='WaldKloster1', cell_fk='09FD56:Skyrim.esm', name='Monastery Westgard',
                              anchor='12E1D2:Skyrim.esm'),
    'BannerBearer': dict(cell='AlteGrenzwachtPart01', cell_fk='010A84:Skyrim.esm', name='Old Borderwatch',
                         anchor='03FB92:Skyrim.esm'),
    # the boss chest stands on a root-covered slope (about 40 degrees): the set lies on the flat ground 290 units east
    'Bloodsworn': dict(cell='FortAdBalorL3', cell_fk='05A727:Skyrim.esm', name="Castle Ad'Balor, Depths",
                       anchor='05CE8E:Skyrim.esm', at=(-1777.0, 5437.0, -81.0)),
    'PowderDuelist': dict(cell='DesertPulverminenL4', cell_fk='0D24BD:Skyrim.esm', name='Powder Mines, Sulfur Stillhouse',
                          anchor='0D2F0A:Skyrim.esm'),
    'StarseerRanger': dict(cell='DesertAltSoltyrisL2', cell_fk='06E4F1:Skyrim.esm', name='Old Soltyris, Firmament',
                           anchor='04601E:Skyrim.esm'),
    'Grovewarden': dict(cell='ShimmeringCove', cell_fk='079F43:Skyrim.esm', name='Shimmering Grove',
                        anchor='07A1C6:Skyrim.esm'),
    'Veilwalker': dict(cell='SchattenechominePart01', cell_fk='0B525D:Skyrim.esm', name='Shadow Echo Mine',
                       anchor='0C03AD:Skyrim.esm'),
    'DustPitBrawler': dict(cell='UndercityBarracks3BashHole', cell_fk='076E70:Skyrim.esm', name='Undercity, Dust Pit',
                           anchor='07A74B:Skyrim.esm'),
    'Eclipse': dict(cell='PilzwaldDungeonBurgLabor', cell_fk='0EB818:Skyrim.esm', name='Fogwatch, Laboratory',
                    anchor='0EBB7D:Skyrim.esm'),
    'StarlingTinker': dict(cell='AgnodLevel01Engine', cell_fk='0A9EB9:Skyrim.esm', name='Agnod, Machine Rooms',
                           anchor='0366CC:Skyrim.esm'),
    # Necromancy (2026-11-29): a grave dungeon's depths, round its large loot chest
    'Deathbinder': dict(cell='DGraeberpfadeL2', cell_fk='0C566D:Skyrim.esm', name='Gravespath, Depths',
                        anchor='13F377:Skyrim.esm'),
    # the Fluted Armor's own set (2026-11-29): the castle smithy's armory gallery, on and round its long table
    'Vanguard': dict(cell='MQ11CaliaCastleSmith', cell_fk='0D9B6D:Skyrim.esm', name="Castle Dal'Galar, Smithy",
                     anchor='0DFF65:Skyrim.esm'),
}
