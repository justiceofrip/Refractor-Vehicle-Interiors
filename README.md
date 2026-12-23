# Refractor vehicle interiors

Modelled crew interiors for Battlefield 2 VR, and a sealed walker cockpit with live camera screens for Battlefield 2142 VR.

**Source only. No game files are included.** The scripts read the vehicles from your own installed game and build the mod from them.

**Status: not yet run in the game or a headset.** Everything below was checked outside the game.

![BF2 interiors](pictures/fleet_overview.jpg)

## Battlefield 2: `bf2-tank-interiors`

- Battlefield 2: M1A2, T-90, Type 98, LAV-25, BTR-90, WZ551, Tunguska, Type 95, M6 Linebacker
- Special Forces: BMP-3 and its M1A2

The gunner's eye rests back from the sight, so you can lean in to the periscope and back out to see the inside. The third-person and wreck models are unchanged.

| Path | What it is |
| --- | --- |
| `tools/` | The Abrams, the mesh reader/writer and the shared build steps |
| `fleet/tools/kit.py` | Parts shared by every vehicle: shell, sight, seats, basket |
| `fleet/vehicles/` | One file per vehicle |
| `fleet/tools/leak.py`, `intrude.py`, `clip.py`, `edges.py` | Checks for gaps, outer hull showing inside, parts running through each other, and dark outlines |

Known flaw: a few small slivers of outer hull may show inside the WZ551, T-90 and M6.

In BF2 VR, "Lock position in gunner seat" is likely to stop you leaning back from the sight.

## Battlefield 2142: `bf2142-walker-cockpit`

![Walker cockpit, preview render](pictures/walker_cockpit.jpg)

A sealed capsule for the EU walker. The pilot sees out through three camera screens.

`vr-client/` holds the changes to [BF2142VR](https://github.com/justiceofrip/BF2142VR), made against commit `7fbc90d`. It draws one extra world view per frame, the same way that mod draws a rifle scope, and shows it on the screen meshes while the game draws them. Copy `src/` over the BF2142VR source, then apply `walker-screens.patch`.

`BF2142VR_WALKER_SCREENS`: unset is one camera per frame, `full` is all three every frame, `off` is see-through screens.

## Building

Needs Python 3.12 with NumPy and Pillow, Blender 5.2, a POSIX shell such as Git Bash, and Visual Studio C++ for the VR client. The scripts still have the folder paths of the PC they were written on (`G:\...`), so change those first.
