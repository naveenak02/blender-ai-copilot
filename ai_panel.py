import bpy
import requests

# =========================
# ⚙️ CONFIG
# =========================
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen:4b"


# =========================
# 🧠 AI FUNCTION
# =========================
def ask_ollama(prompt):
    full_prompt = f"""
You are a Blender assistant.

Rules:
- Only return bpy.ops commands
- No explanation
- No import
- One command per line

User: {prompt}
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": full_prompt,
            "stream": False
        }
    )

    return response.json()["response"].strip()


# =========================
# 🚀 OPERATOR
# =========================
class AI_OT_Run(bpy.types.Operator):
    bl_idname = "ai.run_command"
    bl_label = "Run AI Command"

    def execute(self, context):
        user_input = context.scene.ai_prompt

        try:
            text = user_input.lower()

            # 🧠 Decide simple vs complex
            is_simple = len(text.split()) <= 2

            # ⚡ FAST COMMANDS (only for simple input)
            if is_simple:
                if "delete" in text:
                    exec("bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()", {"bpy": bpy})
                    return {'FINISHED'}

                elif "cube" in text:
                    exec("bpy.ops.mesh.primitive_cube_add()", {"bpy": bpy})
                    return {'FINISHED'}

                elif "sphere" in text:
                    exec("bpy.ops.mesh.primitive_uv_sphere_add()", {"bpy": bpy})
                    return {'FINISHED'}

                elif "light" in text:
                    exec("bpy.ops.object.light_add(type='POINT')", {"bpy": bpy})
                    return {'FINISHED'}

                elif "camera" in text:
                    exec("bpy.ops.object.camera_add()", {"bpy": bpy})
                    return {'FINISHED'}

            # =========================
            # 🧠 AI MULTI-COMMAND MODE
            # =========================
            ai_output = ask_ollama(user_input)

            print("\n--- AI PLAN ---")
            print(ai_output)
            print("----------------\n")

            commands = ai_output.split("\n")

            for cmd in commands:
                cmd = cmd.strip()

                if not cmd:
                    continue

                # 🔒 SAFETY CHECK
                if "bpy.ops" not in cmd:
                    print("Blocked unsafe:", cmd)
                    continue

                print("Executing:", cmd)
                exec(cmd, {"bpy": bpy})

        except Exception as e:
            print("ERROR:", e)

        return {'FINISHED'}
