# /// script
# requires-python = ">=3.12"
# dependencies = []
#
# [tool.orcaslicer.plugin]
# name = "Bridge PA Pipeline Injector"
# description = """
# Automatically injects Klipper SET_PRESSURE_ADVANCE commands per Z layer for bridge calibration.
#
# Why use this?
# Unlike standard flat Pressure Advance tests (Lines/Pattern) which are injected as raw G-code and often break Adaptive Bed Mesh detection, this plugin works with a true multi-body 3D stepped-bridge model.
#
# How to use:
# 1. Load 'bridge_test_prototype.3mf' into OrcaSlicer (as a single object with multiple parts).
# 2. Go to Process > Others > Slicing pipeline plugin, add 'Bridge PA Calibration (Klipper)', and click 'Configure...' to set your PA range.
# 3. Slice at 0.20 mm layer height and print!
# """
# author = "saveorcaklipper"
# version = "1.1.0"
# license = "MIT"
# homepage = "https://github.com"
# changelog = """
# v1.1.0:
# - Added full plugin metadata, documentation, and inline configuration hints.
# - Added ;PA: tags for G-code preview compatibility.
# v1.0.0:
# - Initial release supporting Z-stepped SET_PRESSURE_ADVANCE injection for Klipper.
# """
# ///

import re
import json
import orca
import orca.slicing

class BridgePAPipelineCapability(orca.slicing.SlicingPipelineCapabilityBase):
    def get_name(self) -> str:
        return "Bridge PA Calibration (Klipper)"

    def get_default_config(self) -> dict:
        return {
            "_comment_1": "=== KLIPPER PRESSURE ADVANCE RANGE ===",
            "pa_start": 0.00,
            "pa_step": 0.02,
            "_comment_2": "=== 3D MODEL Z-HEIGHT MATCHING (Must match your Fusion 360 parameters) ===",
            "_formula_hint": "start_z = base_thickness + pillar_height + layer_height (Default: 0.2 + 2.0 + 0.2 = 2.40)",
            "start_z": 2.40,
            "layer_height": 0.20,
            "bridge_count": 6
        }

    def execute(self, ctx) -> orca.ExecutionResult:
        if ctx.step != orca.slicing.Step.psGCodePostProcess:
            return orca.ExecutionResult.success()

        cfg = json.loads(self.get_config())
        start_z = float(cfg.get("start_z", 2.40))
        layer_h = float(cfg.get("layer_height", 0.20))
        count = int(cfg.get("bridge_count", 6))
        pa_start = float(cfg.get("pa_start", 0.00))
        pa_step = float(cfg.get("pa_step", 0.02))

        z_targets = {
            round(start_z + i * layer_h, 2): round(pa_start + i * pa_step, 4)
            for i in range(count)
        }

        with open(ctx.gcode_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        new_lines = []
        for line in lines:
            new_lines.append(line)
            match = re.match(r"^;\s*Z\s*:\s*([0-9.]+)", line.strip())
            if match:
                current_z = round(float(match.group(1)), 2)
                if current_z in z_targets:
                    pa_val = z_targets[current_z]
                    new_lines.append(f"SET_PRESSURE_ADVANCE ADVANCE={pa_val} ; Bridge PA Calibration\n")
                    new_lines.append(f";PA:{pa_val}\n")

        with open(ctx.gcode_path, "w", encoding="utf-8") as f:
            f.writelines(new_lines)

        return orca.ExecutionResult.success("Bridge PA commands injected")

@orca.plugin
class BridgePAPipelinePlugin(orca.base):
    def register_capabilities(self):
        orca.register_capability(BridgePAPipelineCapability)
