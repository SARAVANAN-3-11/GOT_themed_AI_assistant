import bpy
import math
import os
import threading
import sys
import mathutils

# ===============================================================================
#  ❶ CORE CONFIGURATION (Command: RYBAS - Stationary Roar & Throat)
# ===============================================================================
DRAGON_OBJ_NAME = "Mesh_0"
LIGHT_OBJ_NAME  = "Point"

TOTAL_FRAMES    = 150   # 5 seconds for the head to crane upwards

# --- THE TILT FIX ---
# If 'X' makes him twist sideways, change this to 'Y' or 'Z' until he looks straight up.
TILT_AXIS       = 'X'   

# If he tilts DOWN instead of UP, change this to a negative number (e.g., -85.0)
MAX_PITCH_UP    = 85.0  

AUDIO_DIR       = r"E:\Cannibol"
ROAR_WAV        = os.path.join(AUDIO_DIR, "dragon_roar.wav")

# ===============================================================================
#  ❷ GLOBAL STATE & GEOMETRY CACHES
# ===============================================================================
_frame = 1
_roar_fired = False
is_initialized = False

drag_pos   = None
drag_rot   = None
light_loc  = None

# ===============================================================================
#  ❸ SYSTEM INITIALIZATION & GEOMETRY LOCK
# ===============================================================================
def _initialize_system():
    global drag_pos, drag_rot, light_loc
    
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

    # 3. CAPTURE EXACT ORIGINAL PLACEMENT
    try:
        d = bpy.data.objects.get(DRAGON_OBJ_NAME)
        if d:
            if d.animation_data: d.animation_data_clear()
            
            # MEMORIZE EXACT PLACEMENT.
            drag_pos = d.location.copy()
            drag_rot = d.rotation_euler.copy()
            
            # NO DEPTH OFFSET. He starts and stays exactly where he is right now.
            d.location = drag_pos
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
    global _frame, _roar_fired, is_initialized
    try:
        if _frame > TOTAL_FRAMES:
            return None

        if not is_initialized:
            _initialize_system()
            is_initialized = True

        # Fire the Roar sound immediately on Frame 1
        if _frame == 1 and not _roar_fired:
            _roar_fired = True
            _play_sound(ROAR_WAV)

        _lock_viewport_shading()

        # Enforce static light so it never tracks the dragon
        if light_loc and LIGHT_OBJ_NAME in bpy.data.objects:
            bpy.data.objects[LIGHT_OBJ_NAME].location = light_loc

        # ---------------------------------------------------------------------
        # ANIMATION MATH: Stationary, Head Tilts to Roof
        # ---------------------------------------------------------------------
        t = (_frame - 1) / (TOTAL_FRAMES - 1)
        
        # Smoothstep curve: Heavy, smooth upward crane movement
        smooth_t = t * t * (3.0 - 2.0 * t) 
        
        tilt_angle = math.radians(MAX_PITCH_UP) * smooth_t

        d = bpy.data.objects.get(DRAGON_OBJ_NAME)
        if d and drag_pos and drag_rot:
            # Jaw Lock
            if d.data and hasattr(d.data, 'shape_keys') and d.data.shape_keys:
                for kb in d.data.shape_keys.key_blocks:
                    if 'jaw' in kb.name.lower() or 'mouth' in kb.name.lower():
                        kb.value = 0.0

            # EXACT SAME PLACEMENT. ZERO FORWARD MOVEMENT.
            d.location = drag_pos

            # AXIS ROTATION LOGIC:
            d.rotation_mode = 'XYZ'
            if TILT_AXIS == 'X':
                d.rotation_euler.x = drag_rot.x + tilt_angle
                d.rotation_euler.y = drag_rot.y
                d.rotation_euler.z = drag_rot.z
            elif TILT_AXIS == 'Y':
                d.rotation_euler.x = drag_rot.x
                d.rotation_euler.y = drag_rot.y + tilt_angle
                d.rotation_euler.z = drag_rot.z
            elif TILT_AXIS == 'Z':
                d.rotation_euler.x = drag_rot.x
                d.rotation_euler.y = drag_rot.y
                d.rotation_euler.z = drag_rot.z + tilt_angle

        bpy.context.scene.frame_set(_frame)
        _frame += 1
        return 1.0 / 30.0

    except Exception:
        return 1.0 / 30.0

bpy.app.timers.register(_tick, first_interval=0.5, persistent=True)