import subprocess
import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk
import matplotlib

matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Set global design aesthetics
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class ManimGUIv1:
    def __init__(self, root):
        self.root = root
        self.root.title("Manim GUI v1")
        self.root.geometry("1550x980")
        self.root.configure(fg_color="#0f0f11")

        # Core State Tracking Architecture
        self.timeline = []
        self.object_counter = 1
        self.registered_objects = []

        self.create_layout()
        self.update_context_visibility()
        self.refresh_ui_elements()

    def create_layout(self):
        # --- LEFT CONTROLS PANEL ---
        self.left_panel = ctk.CTkFrame(
            self.root, width=560, fg_color="#16161a", corner_radius=12
        )
        self.left_panel.pack(side="left", fill="y", padx=20, pady=20)
        self.left_panel.pack_propagate(False)

        ctk.CTkLabel(
            self.left_panel,
            text="MANIM GUI (vibecoded) v1",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color="#38bdf8",
        ).pack(pady=(15, 10), anchor="w", padx=20)

        # Global Render Settings Deck
        settings_frame = ctk.CTkFrame(
            self.left_panel, fg_color="#1f1f24", corner_radius=8
        )
        settings_frame.pack(fill="x", pady=5, padx=15)

        ctk.CTkLabel(
            settings_frame,
            text="Global Settings & Quality Profiles",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#38bdf8",
        ).pack(anchor="w", padx=15, pady=(8, 2))

        # Project Name input row
        row1 = ctk.CTkFrame(settings_frame, fg_color="transparent")
        row1.pack(fill="x", padx=15, pady=3)
        ctk.CTkLabel(row1, text="Project Name:", width=110, anchor="w").pack(
            side="left"
        )
        self.filename_var = ctk.StringVar(value="my_manim_masterpiece")
        self.filename_entry = ctk.CTkEntry(
            row1,
            textvariable=self.filename_var,
            height=28,
            fg_color="#2a2a30",
            border_width=0,
        )
        self.filename_entry.pack(side="left", fill="x", expand=True)

        # Quality Profile row
        row_q = ctk.CTkFrame(settings_frame, fg_color="transparent")
        row_q.pack(fill="x", padx=15, pady=3)
        ctk.CTkLabel(row_q, text="Quality / FPS:", width=110, anchor="w").pack(
            side="left"
        )
        self.quality_var = ctk.StringVar(value="1080p @ 60 FPS (High)")
        self.quality_combo = ctk.CTkOptionMenu(
            row_q,
            variable=self.quality_var,
            values=[
                "2160p @ 60 FPS (Ultra 4K)",
                "1440p @ 60 FPS (Production)",
                "1080p @ 60 FPS (High)",
                "1080p @ 30 FPS (Standard)",
                "720p @ 30 FPS (Medium)",
                "480p @ 15 FPS (Fast Draft)",
            ],
            height=28,
            fg_color="#2a2a30",
            button_color="#3a3a42",
        )
        self.quality_combo.pack(side="left", fill="x", expand=True)

        # Manual Hex / Color Background Row
        row2 = ctk.CTkFrame(settings_frame, fg_color="transparent")
        row2.pack(fill="x", padx=15, pady=3)
        ctk.CTkLabel(row2, text="Canvas BG (Hex/Str):", width=110, anchor="w").pack(
            side="left"
        )
        self.bg_color_var = ctk.StringVar(value="#000000")
        self.bg_color_entry = ctk.CTkEntry(
            row2,
            textvariable=self.bg_color_var,
            height=28,
            fg_color="#2a2a30",
            border_width=0,
        )
        self.bg_color_entry.pack(side="left", fill="x", expand=True)
        self.bg_color_entry.bind("<KeyRelease>", lambda e: self.trigger_live_preview())

        # Scene Mode switcher
        row3 = ctk.CTkFrame(settings_frame, fg_color="transparent")
        row3.pack(fill="x", padx=15, pady=(3, 10))
        ctk.CTkLabel(row3, text="Engine Mode:", width=110, anchor="w").pack(side="left")
        self.engine_mode_var = ctk.StringVar(value="2D Planar Scene")
        self.engine_combo = ctk.CTkOptionMenu(
            row3,
            variable=self.engine_mode_var,
            values=["2D Planar Scene", "3D Spatial Scene (ThreeDScene)"],
            height=28,
            fg_color="#2a2a30",
            button_color="#3a3a42",
            command=lambda e: self.update_context_visibility(),
        )
        self.engine_combo.pack(side="left", fill="x", expand=True)

        # Main Block Creator Config Module
        self.config_frame = ctk.CTkFrame(
            self.left_panel, fg_color="#1f1f24", corner_radius=8
        )
        self.config_frame.pack(fill="x", pady=10, padx=15)

        ctk.CTkLabel(
            self.config_frame,
            text="Configure Animation Block",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#38bdf8",
        ).pack(anchor="w", padx=15, pady=(8, 2))

        # Core Action Dropdown
        self.action_var = ctk.StringVar(value="Create (Draw Shape)")
        self.action_menu = ctk.CTkOptionMenu(
            self.config_frame,
            variable=self.action_var,
            values=[
                "Create (Draw Shape)",
                "Import SVG Asset",
                "Write Text",
                "Render Math Equation",
                "Animate Property Change",
                "Move To Position",
                "Morph / Transform",
                "FadeOut Object",
            ],
            command=lambda e: self.update_context_visibility(),
            fg_color="#2a2a30",
            button_color="#3a3a42",
        )
        self.action_menu.pack(fill="x", pady=5, padx=15)

        # Dynamic Variable Workspace Container
        self.workspace = ctk.CTkScrollableFrame(
            self.config_frame, fg_color="transparent", height=240
        )
        self.workspace.pack(fill="x", padx=15, pady=2)

        # Shared Component state tracking strings
        self.src_var = ctk.StringVar()
        self.shape_var = ctk.StringVar(value="Circle")
        self.svg_path_var = ctk.StringVar(value="vector_asset.svg")
        self.text_var = ctk.StringVar(value="Manim Studio")
        self.stroke_color_var = ctk.StringVar(value="BLUE")
        self.fill_color_var = ctk.StringVar(value="BLACK")
        self.stroke_width_var = ctk.StringVar(value="4.0")
        self.fill_opacity_var = ctk.StringVar(value="0.0")
        self.scale_factor_var = ctk.StringVar(value="1.0")
        self.morph_mode_var = ctk.StringVar(value="New Object")
        self.exist_target_var = ctk.StringVar()

        # Coordinates & Timing layout sub-block
        coord_time_frame = ctk.CTkFrame(self.config_frame, fg_color="transparent")
        coord_time_frame.pack(fill="x", padx=15, pady=(5, 12))

        # Position layout rows
        self.pos_row = ctk.CTkFrame(coord_time_frame, fg_color="transparent")
        self.pos_row.pack(fill="x", pady=2)
        self.pos_label = ctk.CTkLabel(
            self.pos_row, text="Target Position:", width=110, anchor="w"
        )
        self.pos_label.pack(side="left")
        self.x_entry = ctk.CTkEntry(
            self.pos_row,
            placeholder_text="X",
            width=65,
            height=26,
            fg_color="#2a2a30",
            border_width=0,
        )
        self.x_entry.insert(0, "0.0")
        self.x_entry.pack(side="left", padx=(0, 5))
        self.y_entry = ctk.CTkEntry(
            self.pos_row,
            placeholder_text="Y",
            width=65,
            height=26,
            fg_color="#2a2a30",
            border_width=0,
        )
        self.y_entry.insert(0, "0.0")
        self.y_entry.pack(side="left", padx=(0, 5))
        self.z_entry = ctk.CTkEntry(
            self.pos_row,
            placeholder_text="Z",
            width=65,
            height=26,
            fg_color="#2a2a30",
            border_width=0,
        )
        self.z_entry.insert(0, "0.0")
        self.z_entry.pack(side="left")

        # Duration row
        dur_row = ctk.CTkFrame(coord_time_frame, fg_color="transparent")
        dur_row.pack(fill="x", pady=4)
        ctk.CTkLabel(dur_row, text="Duration (Secs):", width=110, anchor="w").pack(
            side="left"
        )
        self.dur_entry = ctk.CTkEntry(
            dur_row, width=65, height=26, fg_color="#2a2a30", border_width=0
        )
        self.dur_entry.insert(0, "2.0")
        self.dur_entry.pack(side="left")

        # Action Execution Buttons
        ctk.CTkButton(
            self.config_frame,
            text="+ Append Block Step to Sequence",
            fg_color="#0284c7",
            hover_color="#0369a1",
            text_color="white",
            font=ctk.CTkFont(weight="bold"),
            command=self.append_timeline_step,
        ).pack(fill="x", pady=(5, 10), padx=15)

        # Timeline Queue Layout Block
        queue_frame = ctk.CTkFrame(self.left_panel, fg_color="#1f1f24", corner_radius=8)
        queue_frame.pack(fill="both", expand=True, pady=5, padx=15)

        # System Listbox
        self.listbox = tk.Listbox(
            queue_frame,
            bg="#16161a",
            fg="#ffffff",
            bd=0,
            highlightthickness=0,
            font=("Courier New", 10),
            selectbackground="#38bdf8",
            selectforeground="#000",
        )
        self.listbox.pack(fill="both", expand=True, pady=10, padx=15)

        # Step Sequence controls matrix
        matrix_ctrl = ctk.CTkFrame(queue_frame, fg_color="transparent")
        matrix_ctrl.pack(fill="x", padx=15, pady=(2, 12))
        ctk.CTkButton(
            matrix_ctrl,
            text="Delete Selected Step",
            fg_color="#dc2626",
            hover_color="#b91c1c",
            text_color="white",
            height=28,
            command=self.remove_step,
        ).pack(side="left", expand=True, fill="x", padx=(0, 4))
        ctk.CTkButton(
            matrix_ctrl,
            text="Wipe Slate Clean",
            fg_color="#3f3f46",
            hover_color="#27272a",
            text_color="white",
            height=28,
            command=self.wipe_slate,
        ).pack(side="right", expand=True, fill="x", padx=(4, 0))

        # Main Pipeline Run button
        ctk.CTkButton(
            self.left_panel,
            text="RUN COMPILER & GENERATE VIDEO (.MP4)",
            fg_color="#16a34a",
            hover_color="#15803d",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="white",
            height=42,
            command=self.compile_manim_video,
        ).pack(fill="x", pady=(5, 20), padx=15)

        # --- RIGHT SIDE CANVAS PANEL ---
        right_panel = ctk.CTkFrame(self.root, fg_color="#16161a", corner_radius=12)
        right_panel.pack(side="right", fill="both", expand=True, padx=(0, 20), pady=20)

        self.fig = plt.figure(figsize=(6, 4.5), facecolor="black")
        self.recreate_axes()
        self.canvas_widget = FigureCanvasTkAgg(self.fig, master=right_panel)
        self.canvas_widget.get_tk_widget().pack(
            expand=True, fill="both", padx=20, pady=20
        )

    def recreate_axes(self):
        self.fig.clear()
        is_3d = "3D Spatial" in self.engine_mode_var.get()
        if is_3d:
            self.ax = self.fig.add_subplot(111, projection="3d")
            self.ax.set_zlim(-4, 4)
        else:
            self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor("#0d0d0d")
        self.ax.set_xlim(-7, 7)
        self.ax.set_ylim(-4, 4)

    def update_context_visibility(self):
        for widget in self.workspace.winfo_children():
            widget.destroy()

        act = self.action_var.get()
        is_3d = "3D Spatial" in self.engine_mode_var.get()

        if is_3d:
            self.z_entry.pack(side="left")
            self.pos_label.configure(text="Pos (X, Y, Z):")
        else:
            self.z_entry.pack_forget()
            self.pos_label.configure(text="Pos (X, Y):")

        # Full Request Mapping Matrix
        shapes_2d = [
            "Dot",
            "Point",
            "Circle",
            "Ellipse",
            "Arc",
            "ArcBetweenPoints",
            "Sector",
            "Annulus",
            "AnnularSector",
            "Line",
            "DashedLine",
            "Arrow",
            "DoubleArrow",
            "Vector",
            "Polygon",
            "RegularPolygon",
            "Triangle",
            "Square",
            "RoundedRectangle",
            "Rectangle",
            "RoundedPolygon",
            "Star",
            "Cross",
            "CubicBezier",
            "Polygram",
            "Angle",
            "RightAngle",
            "TangentLine",
            "Brace",
            "BraceBetweenPoints",
        ]
        shapes_3d = [
            "Sphere",
            "Cube",
            "Prism",
            "Cone",
            "Cylinder",
            "Torus",
            "Surface",
            "ParametricSurface",
            "SurfaceMesh",
            "ThreeDAxes",
        ]
        active_shapes = shapes_3d if is_3d else shapes_2d

        if act == "Create (Draw Shape)":
            ctk.CTkLabel(self.workspace, text="Geometry Blueprint:").pack(anchor="w")
            ctk.CTkOptionMenu(
                self.workspace,
                variable=self.shape_var,
                values=active_shapes,
                fg_color="#2a2a30",
                button_color="#3a3a42",
            ).pack(fill="x", pady=2)

            self.add_styling_fields()

        elif act == "Import SVG Asset":
            ctk.CTkLabel(self.workspace, text="SVG File Path (ex: asset.svg):").pack(
                anchor="w"
            )
            ctk.CTkEntry(
                self.workspace,
                textvariable=self.svg_path_var,
                fg_color="#2a2a30",
                border_width=0,
            ).pack(fill="x", pady=2)
            self.add_styling_fields()

        elif act in ["Write Text", "Render Math Equation"]:
            ctk.CTkLabel(self.workspace, text="Text/String Input Value:").pack(
                anchor="w"
            )
            ctk.CTkEntry(
                self.workspace,
                textvariable=self.text_var,
                fg_color="#2a2a30",
                border_width=0,
            ).pack(fill="x", pady=2)
            self.add_styling_fields()

        elif act == "Animate Property Change":
            ctk.CTkLabel(self.workspace, text="Select Tracked Target Mobject:").pack(
                anchor="w"
            )
            ctk.CTkOptionMenu(
                self.workspace,
                variable=self.src_var,
                values=self.registered_objects
                if self.registered_objects
                else ["None Available"],
                fg_color="#2a2a30",
                button_color="#3a3a42",
            ).pack(fill="x", pady=2)
            self.add_styling_fields()

        elif act in ["Move To Position", "FadeOut Object"]:
            ctk.CTkLabel(self.workspace, text="Select Tracked Target Mobject:").pack(
                anchor="w"
            )
            ctk.CTkOptionMenu(
                self.workspace,
                variable=self.src_var,
                values=self.registered_objects
                if self.registered_objects
                else ["None Available"],
                fg_color="#2a2a30",
                button_color="#3a3a42",
            ).pack(fill="x", pady=2)

        elif act == "Morph / Transform":
            ctk.CTkLabel(self.workspace, text="Source Mobject:").pack(anchor="w")
            ctk.CTkOptionMenu(
                self.workspace,
                variable=self.src_var,
                values=self.registered_objects
                if self.registered_objects
                else ["None Available"],
                fg_color="#2a2a30",
                button_color="#3a3a42",
            ).pack(fill="x", pady=2)

            ctk.CTkLabel(self.workspace, text="Target Blueprint Type:").pack(
                anchor="w", pady=(4, 0)
            )
            ctk.CTkRadioButton(
                self.workspace,
                text="New Shape Mode",
                variable=self.morph_mode_var,
                value="New Object",
                command=self.update_context_visibility,
            ).pack(anchor="w")
            ctk.CTkRadioButton(
                self.workspace,
                text="Existing Scene Shape",
                variable=self.morph_mode_var,
                value="Existing Object",
                command=self.update_context_visibility,
            ).pack(anchor="w")

            if self.morph_mode_var.get() == "New Object":
                ctk.CTkOptionMenu(
                    self.workspace,
                    variable=self.shape_var,
                    values=active_shapes,
                    fg_color="#2a2a30",
                    button_color="#3a3a42",
                ).pack(fill="x", pady=2)

        self.trigger_live_preview()

    def add_styling_fields(self):
        ctk.CTkLabel(self.workspace, text="Stroke / Outline Color:").pack(anchor="w")
        ctk.CTkOptionMenu(
            self.workspace,
            variable=self.stroke_color_var,
            values=[
                "BLUE",
                "RED",
                "GREEN",
                "YELLOW",
                "PINK",
                "WHITE",
                "PURPLE",
                "GOLD",
                "ORANGE",
                "KEEP CURRENT",
            ],
            fg_color="#2a2a30",
            button_color="#3a3a42",
        ).pack(fill="x", pady=2)

        ctk.CTkLabel(self.workspace, text="Fill Color:").pack(anchor="w")
        ctk.CTkOptionMenu(
            self.workspace,
            variable=self.fill_color_var,
            values=[
                "BLACK",
                "BLUE",
                "RED",
                "GREEN",
                "YELLOW",
                "WHITE",
                "PURPLE",
                "KEEP CURRENT",
            ],
            fg_color="#2a2a30",
            button_color="#3a3a42",
        ).pack(fill="x", pady=2)

        ctk.CTkLabel(self.workspace, text="Fill Opacity (0.0 - 1.0):").pack(anchor="w")
        ctk.CTkEntry(
            self.workspace,
            textvariable=self.fill_opacity_var,
            fg_color="#2a2a30",
            border_width=0,
        ).pack(fill="x", pady=2)

        ctk.CTkLabel(self.workspace, text="Scale multiplier factor:").pack(anchor="w")
        ctk.CTkEntry(
            self.workspace,
            textvariable=self.scale_factor_var,
            fg_color="#2a2a30",
            border_width=0,
        ).pack(fill="x", pady=2)

    def trigger_live_preview(self):
        self.recreate_axes()
        is_3d = "3D Spatial" in self.engine_mode_var.get()

        bg_hex = self.bg_color_var.get().strip()
        if not bg_hex.startswith("#") and bg_hex.upper() == "BLACK":
            bg_hex = "#000000"
        elif not bg_hex.startswith("#") and bg_hex.upper() == "WHITE":
            bg_hex = "#ffffff"

        try:
            self.ax.set_facecolor(bg_hex)
            self.fig.patch.set_facecolor(bg_hex)
        except Exception:
            self.ax.set_facecolor("#0d0d0d")

        current_state = self.generate_state_at_end()
        for obj_id, data in current_state.items():
            if data["visible"]:
                self.draw_element_preview(data, is_3d=is_3d)

        self.canvas_widget.draw()

    def generate_state_at_end(self):
        state = {}
        for step in self.timeline:
            act = step["action"]
            if act in [
                "Create (Draw Shape)",
                "Import SVG Asset",
                "Write Text",
                "Render Math Equation",
            ]:
                state[step["id"]] = {
                    "visible": True,
                    "action_style": act,
                    "shape": step["shape"],
                    "text": step["text"],
                    "stroke_color": step["stroke_color"],
                    "fill_color": step["fill_color"],
                    "opacity": float(
                        step["fill_opacity"] if step["fill_opacity"] else 0
                    ),
                    "scale": float(
                        step["scale_factor"] if step["scale_factor"] else 1.0
                    ),
                    "x": float(step["x"]),
                    "y": float(step["y"]),
                    "z": float(step["z"]),
                }
            elif act == "Animate Property Change" and step["src"] in state:
                if step["stroke_color"] != "KEEP CURRENT":
                    state[step["src"]]["stroke_color"] = step["stroke_color"]
                if step["fill_color"] != "KEEP CURRENT":
                    state[step["src"]]["fill_color"] = step["fill_color"]
                state[step["src"]]["scale"] = float(step["scale_factor"])
            elif act == "Move To Position" and step["src"] in state:
                state[step["src"]]["x"] = float(step["x"])
                state[step["src"]]["y"] = float(step["y"])
                state[step["src"]]["z"] = float(step["z"])
            elif act == "FadeOut Object" and step["src"] in state:
                state[step["src"]]["visible"] = False
        return state

    def draw_element_preview(self, data, is_3d=False):
        c = data["stroke_color"].lower()
        plt_color = (
            c
            if c in ["blue", "red", "green", "yellow", "pink", "white", "purple"]
            else "cyan"
        )
        x, y, z = data["x"], data["y"], data["z"]
        scale = data["scale"]

        if is_3d:
            self.ax.scatter([x], [y], [z], color=plt_color, s=150 * scale)
        else:
            if data["action_style"] == "Create (Draw Shape)" and data["shape"] in [
                "Circle",
                "Sphere",
            ]:
                self.ax.add_patch(
                    plt.Circle((x, y), 1.0 * scale, color=plt_color, fill=False, lw=2)
                )
            elif data["action_style"] in ["Write Text", "Render Math Equation"]:
                self.ax.text(
                    x, y, data["text"], color=plt_color, fontsize=11, ha="center"
                )
            else:
                self.ax.plot(
                    [x - 0.5 * scale, x + 0.5 * scale],
                    [y - 0.5 * scale, y + 0.5 * scale],
                    color=plt_color,
                    lw=2,
                )

    def append_timeline_step(self):
        act = self.action_var.get()
        step_id = f"obj_{self.object_counter}"

        step_data = {
            "id": step_id,
            "action": act,
            "shape": self.shape_var.get(),
            "text": self.text_var.get(),
            "stroke_color": self.stroke_color_var.get(),
            "fill_color": self.fill_color_var.get(),
            "fill_opacity": self.fill_opacity_var.get(),
            "scale_factor": self.scale_factor_var.get(),
            "src": self.src_var.get(),
            "morph_mode": self.morph_mode_var.get(),
            "dest": self.exist_target_var.get(),
            "x": self.x_entry.get(),
            "y": self.y_entry.get(),
            "z": self.z_entry.get(),
            "duration": self.dur_entry.get(),
        }

        if act in [
            "Create (Draw Shape)",
            "Import SVG Asset",
            "Write Text",
            "Render Math Equation",
        ]:
            self.registered_objects.append(step_id)
            self.object_counter += 1

        self.timeline.append(step_data)
        self.refresh_ui_elements()
        self.update_context_visibility()

    def remove_step(self):
        sel = self.listbox.curselection()
        if sel:
            removed = self.timeline.pop(sel[0])
            if removed["id"] in self.registered_objects:
                self.registered_objects.remove(removed["id"])
            self.refresh_ui_elements()
            self.update_context_visibility()

    def wipe_slate(self):
        self.timeline = []
        self.registered_objects = []
        self.object_counter = 1
        self.refresh_ui_elements()
        self.update_context_visibility()

    def refresh_ui_elements(self):
        self.listbox.delete(0, tk.END)
        for idx, s in enumerate(self.timeline):
            self.listbox.insert(
                tk.END,
                f"[{idx + 1}] {s['action']} -> {s['id'] if 'obj_' in s['id'] else s['src']}",
            )
        self.trigger_live_preview()

    def compile_manim_video(self):
        if not self.timeline:
            messagebox.showwarning("Warning", "Timeline queue is empty.")
            return

        # Profile Resolution Switcher Mapping
        prof = self.quality_var.get()
        flag = "-pql"
        if "2160p" in prof:
            flag = "-pqk"
        elif "1440p" in prof:
            flag = "-pqh"
        elif "1080p @ 60" in prof:
            flag = "-pqh"
        elif "720p" in prof:
            flag = "-pqm"

        is_3d = "3D Spatial" in self.engine_mode_var.get()
        scene_parent = "ThreeDScene" if is_3d else "Scene"
        out_name = self.filename_var.get().strip().replace(" ", "_")

        bg_val = self.bg_color_var.get().strip()
        bg_syntax = f"'{bg_val}'" if bg_val.startswith("#") else bg_val

        code = [
            "from manim import *",
            "import numpy as np",
            "",
            f"class GeneratedProductionScene({scene_parent}):",
            "    def construct(self):",
            f"        self.camera.background_color = {bg_syntax}",
            "        m = {}",
        ]

        if is_3d:
            code.append(
                "        self.set_camera_orientation(phi=75 * DEGREES, theta=-45 * DEGREES)"
            )

        for s in self.timeline:
            act = s["action"]
            sid = s["id"]
            pos = (
                f"[{s['x']}, {s['y']}, {s['z']}]"
                if is_3d
                else f"[{s['x']}, {s['y']}, 0]"
            )
            dur = s["duration"]
            op = s["fill_opacity"] if s["fill_opacity"] else "0.0"

            # Dynamic property customization constructor extension definitions
            style_kwargs = f"color={s['stroke_color']}, fill_color={s['fill_color']}, fill_opacity={op}"

            if act == "Create (Draw Shape)":
                shape_cls = s["shape"]
                code.append(
                    f"        m['{sid}'] = {shape_cls}({style_kwargs}).move_to({pos}).scale({s['scale_factor']})"
                )
                code.append(f"        self.play(Create(m['{sid}']), run_time={dur})")

            elif act == "Import SVG Asset":
                code.append(
                    f"        m['{sid}'] = SVGMobject('{s['svg_path_var']}').move_to({pos}).scale({s['scale_factor']})"
                )
                code.append(
                    f"        self.play(DrawBorderThenFill(m['{sid}']), run_time={dur})"
                )

            elif act == "Write Text":
                code.append(
                    f"        m['{sid}'] = Text('{s['text']}', color={s['stroke_color']}).move_to({pos}).scale({s['scale_factor']})"
                )
                code.append(f"        self.play(Write(m['{sid}']), run_time={dur})")

            elif act == "Render Math Equation":
                code.append(
                    f"        m['{sid}'] = MathTex(r'{s['text']}', color={s['stroke_color']}).move_to({pos}).scale({s['scale_factor']})"
                )
                code.append(f"        self.play(Write(m['{sid}']), run_time={dur})")

            elif act == "Animate Property Change":
                src = s["src"]
                anim_cmds = []
                if s["stroke_color"] != "KEEP CURRENT":
                    anim_cmds.append(f"set_color({s['stroke_color']})")
                if s["fill_color"] != "KEEP CURRENT":
                    anim_cmds.append(f"set_fill({s['fill_color']}, opacity={op})")
                if s["scale_factor"] != "1.0":
                    anim_cmds.append(f"scale({s['scale_factor']})")

                if anim_cmds:
                    code.append(
                        f"        self.play(m['{src}'].animate.{'.'.join(anim_cmds)}, run_time={dur})"
                    )

            elif act == "Move To Position":
                code.append(
                    f"        self.play(m['{s['src']}'].animate.move_to({pos}), run_time={dur})"
                )

            elif act == "FadeOut Object":
                code.append(
                    f"        self.play(FadeOut(m['{s['src']}']), run_time={dur})"
                )

            code.append("        self.wait(0.1)\n")

        file_path = f"{out_name}.py"
        with open(file_path, "w") as f:
            f.write("\n".join(code))

        try:
            messagebox.showinfo(
                "Rendering Engine Running", f"Compiling profile preset output..."
            )
            subprocess.run(
                ["manim", flag, file_path, "GeneratedProductionScene"], check=True
            )
            messagebox.showinfo("Success", "Render complete!")
        except Exception as e:
            messagebox.showerror("Error", f"Compiler failure returned: {e}")


if __name__ == "__main__":
    root = ctk.CTk()
    app = ManimGUIv1(root)
    root.mainloop()
