"""Parametric bridge & Pressure Advance calibration generator for OrcaSlicer."""

import traceback
import adsk.core
import adsk.fusion

app = adsk.core.Application.get()
ui  = app.userInterface

def run(_context: str):
    """Entry point called by Fusion 360 when running the script."""
    try:
        design = adsk.fusion.Design.cast(app.activeProduct)
        if not design:
            ui.messageBox('Please open an active Design document.')
            return

        rootComp = design.rootComponent
        userParams = design.userParameters

        # 1. Read existing user parameters or create defaults (API internal units are in cm)
        params_def = {
            'bridge_count': (6, ''),
            'bridge_length': (1.0, 'mm'),      # 10 mm unsupported span
            'beam_width': (0.24, 'mm'),        # 2.4 mm (6 lines at 0.4 mm line width)
            'spacing': (0.6, 'mm'),            # 6 mm pitch between bridges
            'pillar_depth': (0.2, 'mm'),       # 2 mm anchoring depth per pillar
            'pillar_height': (0.2, 'mm'),      # 2 mm starting clearance height
            'bridge_thickness': (0.02, 'mm'),  # 0.2 mm (1 layer per bridge for Z-stepping PA)
            'base_thickness': (0.02, 'mm')     # 0.2 mm single-layer base footprint
        }

        vals = {}
        for name, (default_val, unit) in params_def.items():
            param = userParams.itemByName(name)
            if not param:
                valInput = adsk.core.ValueInput.createByReal(default_val)
                param = userParams.add(name, valInput, unit, '')
            vals[name] = param.value

        count = int(vals['bridge_count'])
        b_len = vals['bridge_length']
        b_wid = vals['beam_width']
        spac = vals['spacing']
        p_dep = vals['pillar_depth']
        p_hei = vals['pillar_height']
        b_thi = vals['bridge_thickness']
        base_t = vals['base_thickness']

        sketches = rootComp.sketches
        extrudes = rootComp.features.extrudeFeatures
        xyPlane = rootComp.xYConstructionPlane

        # 2. Create continuous single-layer base (ensures Adaptive Bed Mesh detection)
        base_sketch = sketches.add(xyPlane)
        total_w = count * spac
        total_d = b_len + 2 * p_dep
        base_sketch.sketchCurves.sketchLines.addTwoPointRectangle(
            adsk.core.Point3D.create(0, 0, 0),
            adsk.core.Point3D.create(total_w, total_d, 0)
        )
        base_ext = extrudes.addSimple(
            base_sketch.profiles.item(0),
            adsk.core.ValueInput.createByReal(base_t),
            adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        )
        base_ext.bodies.item(0).name = "Base"

        # 3. Loop to create stepped pillars (+0.2 mm per bridge) and independent bridge bodies
        for i in range(count):
            x0 = i * spac + (spac - b_wid) / 2.0
            x1 = x0 + b_wid

            # Step pillar height by 0.2 mm (0.02 cm) per index so each bridge prints on its own Z layer
            current_p_hei = p_hei + (i * 0.02)

            # Front and rear support pillars (joined to Base)
            pil_sketch = sketches.add(xyPlane)
            pil_sketch.sketchCurves.sketchLines.addTwoPointRectangle(
                adsk.core.Point3D.create(x0, 0, base_t),
                adsk.core.Point3D.create(x1, p_dep, base_t)
            )
            pil_sketch.sketchCurves.sketchLines.addTwoPointRectangle(
                adsk.core.Point3D.create(x0, p_dep + b_len, base_t),
                adsk.core.Point3D.create(x1, total_d, base_t)
            )
            profs = adsk.core.ObjectCollection.create()
            profs.add(pil_sketch.profiles.item(0))
            profs.add(pil_sketch.profiles.item(1))
            extrudes.addSimple(
                profs,
                adsk.core.ValueInput.createByReal(current_p_hei),
                adsk.fusion.FeatureOperations.JoinFeatureOperation
            )

            # Bridge resting ON TOP of the pillars (separate body named Bridge_1, Bridge_2...)
            z_bridge = base_t + current_p_hei
            br_sketch = sketches.add(xyPlane)
            br_sketch.sketchCurves.sketchLines.addTwoPointRectangle(
                adsk.core.Point3D.create(x0, 0, z_bridge),
                adsk.core.Point3D.create(x1, total_d, z_bridge)
            )
            br_ext = extrudes.addSimple(
                br_sketch.profiles.item(0),
                adsk.core.ValueInput.createByReal(b_thi),
                adsk.fusion.FeatureOperations.NewBodyFeatureOperation
            )
            br_ext.bodies.item(0).name = f"Bridge_{i+1}"

        ui.messageBox(f"Generation complete: Base + {count} stepped bridges created!")

    except:
        app.log(f'Failed:\n{traceback.format_exc()}')
        ui.messageBox(f'Generation error:\n{traceback.format_exc()}')
