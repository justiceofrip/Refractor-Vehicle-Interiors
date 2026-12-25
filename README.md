# Tank Interiors for BF2 VR

Modelled crew interiors for the tanks, APCs and anti-air vehicles in [BF2-VR](https://github.com/Gawkyorange5/BF2-VR). Sit back from the sight and you are inside the vehicle. Lean in and you are on the periscope. In DZB2 the gunner aims on a camera screen instead:

![Gun camera screens](pictures/gun-camera-screens.jpg)

![BF2 interiors](pictures/fleet_overview.jpg)

## Install

1. Download **[BF2TankInteriorsSetup.exe](https://github.com/justiceofrip/Refractor-Vehicle-Interiors/releases/latest/download/BF2TankInteriorsSetup.exe)**. If Windows warns about it, choose More info, then Run anyway.
2. Run it, check it found your Battlefield 2 folder, and click **Install**.

Then start BF2-VR the way you always do and get in a tank. You need Battlefield 2 1.5 with BF2-VR already working.

- **Battlefield 2:** M1A2, T-90, Type 98, LAV-25, BTR-90, WZ551, Tunguska, Type 95, M6 Linebacker
- **Special Forces**, if you have it: all of those, plus the BMP-3 and its own M1A2
- **DZB2**, if you have it: `bf3_abrams`, `bf3_t90`, `bf4_ztz99` and `ff_l2a6m` (Leopard 2A6M). Made for version 20260211. The installer tells you at the end whether it found DZB2. If you add or update DZB2 later, run it again.

**Status:** a player reports the normal BF2 vehicles work in BF2-VR. The DZB2 tanks load and run in the normal desktop game, but have not been run in the full DZB2 mod or in a headset yet, and the new camera screens have only been checked in renders, so please [report anything odd](https://github.com/justiceofrip/Refractor-Vehicle-Interiors/issues).

### Good to know

- The installer turns off "Lock position in gunner seat" in the VR settings, because that setting stops you leaning. Untick the box if you want to keep it.
- In BF2-VR 1.3, don't use **This Vehicle's Camera** in a tank gunner seat. An edited view shows the outside of the hull instead of the interior. **Reset Camera** brings the interior back.
- Some online servers check for changed files. If one turns you away, run the installer again and click **Uninstall**.
- Uninstall puts everything back. The installer adds its own archives and one or two lines to `ClientArchives.con` and `ServerArchives.con`. It does not change the game's own archives.
- A few small slivers of outer hull may show inside the WZ551, T-90 and M6.

---

# Source

The rest of this page is for people who want to build or change things.

## Battlefield 2: `bf2-tank-interiors`

| Path | What it is |
| --- | --- |
| `tools/` | The Abrams, the mesh reader/writer and the shared build steps |
| `fleet/tools/kit.py` | Parts shared by every vehicle: shell, sight, seats, basket |
| `fleet/vehicles/` | One file per vehicle |
| `screen/` | The gun camera screen: its texture, its shape, and the clearance checks |
| `dzb2/` | Fits the interiors into DZB2's own tanks, with its checks |
| `installer/` | The installer and its build script |
| `fleet/tools/leak.py`, `intrude.py`, `clip.py`, `edges.py` | Checks for gaps, outer hull showing inside, parts running through each other, and dark outlines |

## Battlefield 2142: `bf2142-walker-cockpit`

![Walker cockpit, preview render](pictures/walker_cockpit.jpg)

Source only for now, and not yet run in the game. A sealed capsule for the EU walker. The pilot sees out through three camera screens.

`vr-client/` holds the changes to [BF2142VR](https://github.com/justiceofrip/BF2142VR), made against commit `7fbc90d`. It draws one extra world view per frame, the same way that mod draws a rifle scope, and shows it on the screen meshes while the game draws them. Copy `src/` over the BF2142VR source, then apply `walker-screens.patch`.

`BF2142VR_WALKER_SCREENS`: unset is one camera per frame, `full` is all three every frame, `off` is see-through screens.

## Building

Needs Python 3.12 with NumPy and Pillow, Blender 5.2, a POSIX shell such as Git Bash, and Visual Studio C++ for the VR client. The scripts still have the folder paths of the PC they were written on (`G:\...`), so change those first.
