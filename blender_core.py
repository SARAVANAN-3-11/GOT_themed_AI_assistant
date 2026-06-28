import bpy
import math
import os
import threading
import sys
import mathutils

# ===============================================================================
#  ❶ CORE CONFIGURATION (Slow Flow, Flawless Original Placement)
# ===============================================================================
DRAGON_OBJ_NAME = "Mesh_0"
LIGHT_OBJ_NAME  = "Point"

TOTAL_FRAMES    = 300   # 10 full seconds of slow, heavy approach
START_DEPTH     = 12.0  # Starts 12 units deep in the pitch black void

AUDIO_DIR       = r"E:\Cannibol"
BREATHE_WAV     = os.path.join(AUDIO_DIR, "dragon_breathe.wav")

# ===============================================================================
#  ❷ GLOBAL STATE & GEOMETRY CACHES
# ===============================================================================
_frame = 1
_breathe_fired = False
is_initialized = False

drag_pos   = None
drag_rot   = None
travel_vec = None
light_loc  = None

# ===============================================================================
#  ❸ SYSTEM INITIALIZATION & GEOMETRY LOCK
# ===============================================================================
def _initialize_system():
    global drag_pos, drag_rot, travel_vec, light_loc
    
    # 1. Force Pure Black World
    try:
        if not bpy.data.worlds:
            bpy.data.worlds.new("VoidCave")
        w = bpy.data.worlds[0]
        w.use_nodes = True
        w.node_tree.nodes.clear()
        bg = w.node_tree.nodes.new("ShaderNodeBackground")
        out = w.node_tree.nodes.new("ShaderNodeOutputWorld")
        bg.inputs[0].default_value = (0.0, 0.0, 0.0, 1.0)
        w.node_tree.links.new(bg.outputs[0], out.inputs[0])
    except: pass

    # 2. Sever and Freeze the Spotlight
    try:
        l = bpy.data.objects.get(LIGHT_OBJ_NAME)
        if l:
            if l.animation_data: l.animation_data_clear()
            if l.parent: l.parent = None
            light_loc = l.location.copy()
    except: pass

    # 3. FIND CAMERA FOR THE SNIPER RAY
    cam_pos = None
    try:
        for window in bpy.context.window_manager.windows:
            for area in window.screen.areas:
                if area.type == 'VIEW_3D':
                    for space in area.spaces:
                        if space.type == 'VIEW_3D' and space.region_3d:
                            inv_mat = space.region_3d.view_matrix.inverted()
                            cam_pos = inv_mat.translation
                            break
    except: pass

    try:
        d = bpy.data.objects.get(DRAGON_OBJ_NAME)
        if d:
            if d.animation_data: d.animation_data_clear()
            
            # EXACT ORIGINAL PLACEMENT. NO OFFSETS. NO MATH.
            # This ensures he finishes exactly where you put him in your image.
            drag_pos = d.location.copy()
            drag_rot = d.rotation_euler.copy()

            # EXACT SAME SNIPER RAY FLOW:
            if cam_pos:
                travel_vec = drag_pos - cam_pos 
                travel_vec.normalize()
            else:
                travel_vec = mathutils.Vector((0.0, -1.0, 0.0))
                
            # Shove the dragon 12 units deep into the dark for Frame 1
            d.location = drag_pos + (travel_vec * START_DEPTH)
    except: pass

    # 4. BRUTE-FORCE UI WIPEOUT
    try:
        bpy.context.preferences.view.show_status_bar = False
        for window in bpy.context.window_manager.windows:
            for area in window.screen.areas:
                if area.type == 'VIEW_3D':
                    with bpy.context.temp_override(window=window, area=area):
                        bpy.ops.screen.screen_full_area(use_hide_panels=True)
                    break 
    except: pass

def _lock_viewport_shading():
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                for space in area.spaces:
                    if space.type == 'VIEW_3D':
                        try:
                            space.shading.type = 'RENDERED'
                            space.shading.use_scene_lights = True
                            space.shading.use_scene_world = True
                            space.overlay.show_overlays = False
                            space.show_gizmo = False
                        except: pass

def _play_sound(path):
    if not os.path.exists(path): return
    def _run():
        try:
            import winsound
            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
        except: pass
    threading.Thread(target=_run, daemon=True).start()

# ===============================================================================
#  ❹ ACTIVE FRAME ENGINE
# ===============================================================================
def _tick():
    global _frame, _breathe_fired, is_initialized
    try:
        if _frame > TOTAL_FRAMES:
            return None

        if not is_initialized:
            _initialize_system()
            is_initialized = True

        if _frame == 1 and not _breathe_fired:
            _breathe_fired = True
            _play_sound(BREATHE_WAV)

        _lock_viewport_shading()

        # Enforce static light so it never tracks the dragon
        if light_loc and LIGHT_OBJ_NAME in bpy.data.objects:
            bpy.data.objects[LIGHT_OBJ_NAME].location = light_loc

        # ---------------------------------------------------------------------
        # MOVEMENT MATH: Gliding down the exact ray to YOUR placement
        # ---------------------------------------------------------------------
        t = (_frame - 1) / (TOTAL_FRAMES - 1)
        
        # Smoothstep curve: Starts extremely slow, glides, stops naturally
        smooth_t = t * t * (3.0 - 2.0 * t) 
        
        current_offset = START_DEPTH * (1.0 - smooth_t)

        d = bpy.data.objects.get(DRAGON_OBJ_NAME)
        if d and drag_pos and travel_vec:
            # Jaw Lock
            if d.data and hasattr(d.data, 'shape_keys') and d.data.shape_keys:
                for kb in d.data.shape_keys.key_blocks:
                    if 'jaw' in kb.name.lower() or 'mouth' in kb.name.lower():
                        kb.value = 0.0

            # EXACT SAME TRANSLATION YOU APPROVED:
            d.location = drag_pos + (travel_vec * current_offset)

            # Locked Stare Rotation
            d.rotation_mode = 'XYZ'
            d.rotation_euler = drag_rot

        bpy.context.scene.frame_set(_frame)
        _frame += 1
        return 1.0 / 30.0

    except Exception:
        return 1.0 / 30.0

bpy.app.timers.register(_tick, first_interval=0.5, persistent=True)