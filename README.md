# OrcaSlicer Bridge Adaptive Pressure Advance Calibration (Adaptive Bed Mesh Compatible)

A parametric bridge calibration test and native **OrcaSlicer 2.5+** slicing pipeline plugin for **Klipper**, designed specifically to calibrate OrcaSlicer's **Adaptive Pressure Advance for bridges**.

### Why this test?
OrcaSlicer introduced **Adaptive Pressure Advance (PA) for bridges**, allowing different PA values specifically during bridging moves. However, there is currently no built-in calibration pattern in OrcaSlicer to quickly dial in this setting.

Additionally, standard flat Pressure Advance tests in OrcaSlicer (*Lines* or *Pattern*) are injected directly as raw G-code during slicing. Because they are not real 3D mesh objects, **Adaptive Bed Mesh** (`EXCLUDE_OBJECT` / Klipper adaptive mesh) often fails to detect their bounding box properly.

This project solves both issues by using:
1. **Dedicated Bridge PA Calibration:** Isolates bridging behavior across a range of Pressure Advance values so you can find the cleanest, sag-free bridge setting.
2. **Adaptive Bed Mesh Compatibility:** A **single-layer continuous base footprint** (`54 × 19 mm`) that guarantees accurate Adaptive Bed Mesh probing.
3. **Realistic Anchoring:** **Z-stepped bridge spans** (`+0.20 mm` per bridge) resting on top of sturdy `5 × 6 mm` support pillars.
4. **Automated G-code Injection:** A **native OrcaSlicer Python plugin** that automatically injects `SET_PRESSURE_ADVANCE` commands at each bridge's exact Z height.

---

## 📁 Repository Files

| File | Purpose |
| :--- | :--- |
| **`bridge_pa_pipeline_plugin.py`** | Native OrcaSlicer 2.5+ plugin that injects Klipper PA commands per Z layer. |
| **`bridge_test_prototype.3mf`** | Ready-to-slice 3MF model (6 bridges, 7 mm span, 5.0 mm width, 5 × 6 mm pillars). |
| **`bridge_test_prototype.f3d`** | Native Autodesk Fusion 360 parametric source file (recommended for easy customization). |
| **`BridgeTestF3D.py`** | Fusion 360 Python script to procedurally generate the stepped bridge model from scratch. |
| **`bridge_parameters.csv`** | Fusion 360 user parameters table (comma-separated, 6-column format). |

---

## 🚀 Tutorial 1: Easy Mode (Using the Pre-Built 3MF Model)

Use this method if you want to calibrate your bridge Pressure Advance immediately without opening any CAD software.

### Step 1: Install the OrcaSlicer Plugin
1. Download `bridge_pa_pipeline_plugin.py`.
2. Open **OrcaSlicer** (v2.5.0 or newer) and go to **File > Plugins**.
3. Click the dropdown arrow next to *Browse plugins* > **Install local plugin**, and select `bridge_pa_pipeline_plugin.py`.
4. Check the **Enable** box next to **Bridge PA Pipeline Injector**.

![Plugin Installed](images/01_plugin_installed.png)

### Step 2: Import the 3MF Model
1. Drag and drop `bridge_test_prototype.3mf` onto the build plate.
2. **Important import popups:**
   * When OrcaSlicer asks if the file dimensions are in **inches** (*convert from inches to millimeters?*), click **No**.
   * When OrcaSlicer asks to load the file as a **single object with multiple parts**, click **Yes**.
3. Ensure your **Layer height** and **First layer height** are set to **`0.20 mm`**.

### Step 3: Activate & Configure the Plugin
1. Go to **Process > Global > Others** and scroll down to **Slicing pipeline plugin**.
2. Click **`+ Add plugin`** and select **Bridge PA Calibration (Klipper)**.

![Add Pipeline Plugin](images/02_pipeline_add.png)

3. Click **`Configure...`** just below to set your PA range (default: `0.00` to `0.10` with a `0.02` step):
   ```json
   {
     "pa_start": 0.00,
     "pa_step": 0.02,
     "start_z": 2.40,
     "layer_height": 0.20,
     "bridge_count": 6
   }
   ```
4. Click **Slice plate**.

### Step 4: How to Verify the Pressure Advance Gradient
* **During normal slicing (3MF preview):** OrcaSlicer's 3D preview will show a uniform Pressure Advance color across the whole model because post-processing plugins run *after* the visual preview is generated.

![Uniform Preview Before Export](images/03_preview_before_gcode.png)

* **Verifying in the exported G-code:** To visually confirm the PA gradient in OrcaSlicer, click **Export G-code file**, then drag and drop the exported `.gcode` file back into OrcaSlicer and switch the preview dropdown to **Pressure Advance**. Each bridge will clearly display its own PA step:

![Verified G-code PA Gradient](images/04_preview_gcode_pa.png)

---

## 🛠️ Tutorial 2: Custom Mode (Generating Your Own Model in Fusion 360)

If you want to test longer spans (e.g., 15 mm or 30 mm), more bridges, or different pillar heights, we recommend editing the provided **`.f3d`** file directly, or generating a fresh model via script.

### Option A: Edit the `.f3d` File (Recommended)
1. Open `bridge_test_prototype.f3d` in **Autodesk Fusion 360**.
2. Go to **Modify > Change Parameters** and adjust your desired dimensions (`bridge_length`, `beam_width`, `pillar_depth`, `pillar_height`, etc.).
3. Right-click the root component in the left browser tree > **Save As Mesh** > select **3MF**.

### Option B: Generate from Scratch Using the Script & CSV
1. Open a blank design in **Fusion 360**.
2. Go to **Modify > Change Parameters**, click **Import**, and load `bridge_parameters.csv`.
3. Press `Shift + S` (**Utilities > Scripts and Add-Ins**), create/select `BridgeTestF3D.py`, and click **Run**.

![Fusion 360 Script Menu](images/05_fusion_scripts.png)

4. Once generated, right-click the root component > **Save As Mesh** > select **3MF**.

![Fusion 360 Generated Model](images/06_fusion_generated.png)

### Important: Syncing Your Custom Model with OrcaSlicer
1. **Import popups:** When dropping your custom `.3mf` into OrcaSlicer, answer **No** to the inches conversion prompt, and **Yes** to loading as a single object with multiple parts.
2. **Configure `Bridge_X` objects for clean, anchored bridging:** Go to the **Objects** tab in the left panel, select all `Bridge_X` parts, and apply these settings:
   * **Wall generator = `Classic`** (prevents Arachne from varying the number of bridge lines between steps).
   * **Wall loops = `1`** (creates a single outer perimeter that anchors the bridge onto the `5 × 6 mm` pillars).
   * **Top shell layers = `0`** (ensures the entire inner span is sliced as pure parallel bridge lines).
3. **Update `start_z` and `bridge_count` in the plugin:** If you changed `base_thickness`, `pillar_height`, or `bridge_count` in Fusion 360, click **`Configure...`** on the plugin in OrcaSlicer and update `start_z` using this formula:
   $$\text{start\_z} = \text{base\_thickness} + \text{pillar\_height} + \text{layer\_height}$$
   *(For example, if you increased `pillar_height` to `4.0 mm` with a `0.2 mm` base and `0.2 mm` layer height, set `"start_z": 4.40`).*
