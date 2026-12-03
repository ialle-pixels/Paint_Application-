
import tkinter as tk
from tkinter import ttk, colorchooser, filedialog, messagebox
from PIL import Image, ImageDraw, ImageTk
from PIL import ImageOps
import os

# ==========================================
# PAINT APPLICATION
# ==========================================

# Theme colors
BG_COLOR = "#EAF2FF"
PANEL_COLOR = "#FFFFFF"
PRIMARY_COLOR = "#3977D5"
DARK_COLOR = "#214B87"
TEXT_COLOR = "#243B5A"
CANVAS_COLOR = "#FFFFFF"

# Main window
root = tk.Tk()
root.title("My Paint Application")
root.geometry("1150x780")
root.minsize(850, 600)
root.configure(bg=BG_COLOR)

# Application variables
current_color = "#000000"
brush_size = tk.IntVar(value=5)
current_tool = tk.StringVar(value="Brush")

last_x = None
last_y = None
start_x = None
start_y = None
preview_shape = None

# Image storage
image_width = 1000
image_height = 620

drawing_image = Image.new(
    "RGB", (image_width, image_height), CANVAS_COLOR
)
image_draw = ImageDraw.Draw(drawing_image)

display_image = None
canvas_image_id = None

# ==========================================
# FUNCTIONS
# ==========================================

def update_canvas_image():
    """Refresh the displayed image on the canvas."""
    global display_image, canvas_image_id

    display_image = ImageTk.PhotoImage(drawing_image)

    if canvas_image_id is None:
        canvas_image_id = canvas.create_image(
            0, 0, anchor="nw", image=display_image
        )
        canvas.tag_lower(canvas_image_id)
    else:
        canvas.itemconfig(canvas_image_id, image=display_image)


def update_color_display():
    color_display.config(bg=current_color)


def choose_color():
    """Open the color selection dialog."""
    global current_color

    selected_color = colorchooser.askcolor(
        color=current_color,
        title="Choose Your Drawing Color"
    )

    if selected_color and selected_color[1]:
        current_color = selected_color[1]
        update_color_display()


def select_tool(tool):
    """Change the active drawing tool."""
    global current_tool
    current_tool = tool
    tool_label.config(text=f"Current Tool: {tool}")


def get_active_color():
    """Return white when using the eraser."""
    if current_tool == "Eraser":
        return CANVAS_COLOR
    return current_color


def start_drawing(event):
    """Handle mouse click on the canvas."""
    global last_x, last_y, start_x, start_y, preview_shape

    x = max(0, min(event.x, image_width - 1))
    y = max(0, min(event.y, image_height - 1))

    last_x = x
    last_y = y
    start_x = x
    start_y = y
    preview_shape = None

    if current_tool == "Brush" or current_tool == "Eraser":
        color = get_active_color()
        size = brush_size.get()

        # Draw a dot when the user clicks without dragging
        image_draw.ellipse(
            (x - size / 2, y - size / 2,
             x + size / 2, y + size / 2),
            fill=color
        )
        update_canvas_image()


def draw(event):
    """Handle mouse movement while drawing."""
    global last_x, last_y, preview_shape

    if last_x is None or last_y is None:
        return

    x = max(0, min(event.x, image_width - 1))
    y = max(0, min(event.y, image_height - 1))

    size = brush_size.get()
    color = get_active_color()

    if current_tool in ("Brush", "Eraser"):
        # Draw a smooth line on the saved image
        image_draw.line(
            (last_x, last_y, x, y),
            fill=color,
            width=size
        )

        # Round the ends of the brush strokes
        radius = size / 2
        image_draw.ellipse(
            (x - radius, y - radius,
             x + radius, y + radius),
            fill=color
        )

        update_canvas_image()

    elif current_tool in ("Line", "Rectangle", "Oval"):
        # Remove the previous temporary shape
        if preview_shape is not None:
            canvas.delete(preview_shape)

        if current_tool == "Line":
            preview_shape = canvas.create_line(
                start_x, start_y, x, y,
                fill=current_color,
                width=size
            )

        elif current_tool == "Rectangle":
            preview_shape = canvas.create_rectangle(
                start_x, start_y, x, y,
                outline=current_color,
                width=size
            )

        elif current_tool == "Oval":
            preview_shape = canvas.create_oval(
                start_x, start_y, x, y,
                outline=current_color,
                width=size
            )

    last_x = x
    last_y = y


def stop_drawing(event):
    """Finish drawing a shape or freehand stroke."""
    global last_x, last_y, preview_shape

    if current_tool in ("Line", "Rectangle", "Oval"):
        x = max(0, min(event.x, image_width - 1))
        y = max(0, min(event.y, image_height - 1))

        size = brush_size.get()

        if current_tool == "Line":
            image_draw.line(
                (start_x, start_y, x, y),
                fill=current_color,
                width=size
            )

        elif current_tool == "Rectangle":
            image_draw.rectangle(
                (start_x, start_y, x, y),
                outline=current_color,
                width=size
            )

        elif current_tool == "Oval":
            image_draw.ellipse(
                (start_x, start_y, x, y),
                outline=current_color,
                width=size
            )

        if preview_shape is not None:
            canvas.delete(preview_shape)
            preview_shape = None

        update_canvas_image()

    last_x = None
    last_y = None


def clear_canvas():
    """Clear the entire drawing area."""
    global drawing_image, image_draw

    answer = messagebox.askyesno(
        "Clear Canvas",
        "Are you sure you want to clear the canvas?"
    )

    if answer:
        drawing_image = Image.new(
            "RGB",
            (image_width, image_height),
            CANVAS_COLOR
        )
        image_draw = ImageDraw.Draw(drawing_image)
        update_canvas_image()


def open_image():
    """Open an existing image file."""
    global drawing_image, image_draw

    file_path = filedialog.askopenfilename(
        title="Open Image",
        filetypes=[
            ("Image Files", "*.png *.jpg *.jpeg *.bmp *.gif"),
            ("PNG Files", "*.png"),
            ("JPEG Files", "*.jpg *.jpeg"),
            ("All Files", "*.*")
        ]
    )

    if not file_path:
        return

    try:
        loaded_image = Image.open(file_path).convert("RGB")

        # Resize image to fit the canvas while preserving proportions
        loaded_image.thumbnail(
            (image_width, image_height),
            Image.Resampling.LANCZOS
        )

        # Create a white background
        drawing_image = Image.new(
            "RGB",
            (image_width, image_height),
            CANVAS_COLOR
        )

        # Center the loaded image
        x = (image_width - loaded_image.width) // 2
        y = (image_height - loaded_image.height) // 2

        drawing_image.paste(loaded_image, (x, y))

        image_draw = ImageDraw.Draw(drawing_image)
        update_canvas_image()

        messagebox.showinfo(
            "Image Opened",
            "Your image has been loaded successfully!"
        )

    except Exception as error:
        messagebox.showerror(
            "Error",
            f"Unable to open image:\n{error}"
        )


def save_image():
    """Save the drawing as an image."""
    file_path = filedialog.asksaveasfilename(
        title="Save Your Drawing",
        defaultextension=".png",
        filetypes=[
            ("PNG Image", "*.png"),
            ("JPEG Image", "*.jpg"),
            ("BMP Image", "*.bmp")
        ]
    )

    if not file_path:
        return

    try:
        image_to_save = drawing_image

        # JPEG does not support transparency, so RGB is used
        if file_path.lower().endswith((".jpg", ".jpeg")):
            image_to_save = drawing_image.convert("RGB")

        image_to_save.save(file_path)

        messagebox.showinfo(
            "Saved Successfully",
            f"Your drawing has been saved!\n\n{file_path}"
        )

    except Exception as error:
        messagebox.showerror(
            "Save Error",
            f"Unable to save image:\n{error}"
        )


# ==========================================
# MAIN INTERFACE
# ==========================================

# Header
header = tk.Frame(root, bg=PRIMARY_COLOR, height=75)
header.pack(fill="x")
header.pack_propagate(False)

title_label = tk.Label(
    header,
    text="🎨  MY PAINT STUDIO",
    font=("Arial", 22, "bold"),
    bg=PRIMARY_COLOR,
    fg="white"
)
title_label.pack(side="left", padx=25, pady=15)

subtitle = tk.Label(
    header,
    text="Create • Draw • Design",
    font=("Arial", 11),
    bg=PRIMARY_COLOR,
    fg="white"
)
subtitle.pack(side="right", padx=25)

# Main content
main_frame = tk.Frame(root, bg=BG_COLOR)
main_frame.pack(fill="both", expand=True, padx=15, pady=12)

# Toolbar
toolbar = tk.Frame(
    main_frame,
    bg=PANEL_COLOR,
    width=175,
    highlightbackground="#D5E2F5",
    highlightthickness=1
)
toolbar.pack(side="left", fill="y", padx=(0, 12))
toolbar.pack_propagate(False)

# Toolbar title
tk.Label(
    toolbar,
    text="TOOLS",
    font=("Arial", 14, "bold"),
    bg=PANEL_COLOR,
    fg=DARK_COLOR
).pack(pady=(18, 12))

# Tool buttons
def create_tool_button(text, tool):
    button = tk.Button(
        toolbar,
        text=text,
        font=("Arial", 10, "bold"),
        bg="#EDF4FF",
        fg=TEXT_COLOR,
        activebackground=PRIMARY_COLOR,
        activeforeground="white",
        relief="flat",
        cursor="hand2",
        width=17,
        pady=7,
        command=lambda: select_tool(tool)
    )
    button.pack(padx=10, pady=4)


create_tool_button("🖌  Brush", "Brush")
create_tool_button("🧽  Eraser", "Eraser")
create_tool_button("📏  Line", "Line")
create_tool_button("▭  Rectangle", "Rectangle")
create_tool_button("◯  Oval", "Oval")

# Divider
tk.Frame(
    toolbar,
    bg="#DCE6F4",
    height=2
).pack(fill="x", padx=12, pady=12)

# Color section
tk.Label(
    toolbar,
    text="DRAWING COLOR",
    font=("Arial", 9, "bold"),
    bg=PANEL_COLOR,
    fg=DARK_COLOR
).pack(pady=5)

color_display = tk.Label(
    toolbar,
    bg=current_color,
    width=8,
    height=2,
    relief="solid",
    bd=1
)
color_display.pack(pady=5)

tk.Button(
    toolbar,
    text="🎨 Choose Color",
    font=("Arial", 9, "bold"),
    bg=PRIMARY_COLOR,
    fg="white",
    activebackground=DARK_COLOR,
    activeforeground="white",
    relief="flat",
    cursor="hand2",
    command=choose_color
).pack(pady=5, padx=10, fill="x")

# Brush size
tk.Label(
    toolbar,
    text="BRUSH SIZE",
    font=("Arial", 9, "bold"),
    bg=PANEL_COLOR,
    fg=DARK_COLOR
).pack(pady=(15, 5))

size_label = tk.Label(
    toolbar,
    text="5 px",
    font=("Arial", 10, "bold"),
    bg=PANEL_COLOR,
    fg=PRIMARY_COLOR
)
size_label.pack()

def update_brush_size(value):
    brush_size.set(int(float(value)))
    size_label.config(text=f"{brush_size.get()} px")

size_slider = tk.Scale(
    toolbar,
    from_=1,
    to=40,
    orient="horizontal",
    variable=brush_size,
    command=update_brush_size,
    bg=PANEL_COLOR,
    fg=TEXT_COLOR,
    highlightthickness=0,
    troughcolor="#D8E6FA",
    activebackground=PRIMARY_COLOR,
    length=145
)
size_slider.pack(pady=5)

# Divider
tk.Frame(
    toolbar,
    bg="#DCE6F4",
    height=2
).pack(fill="x", padx=12, pady=12)

# File actions
tk.Label(
    toolbar,
    text="CANVAS ACTIONS",
    font=("Arial", 9, "bold"),
    bg=PANEL_COLOR,
    fg=DARK_COLOR
).pack(pady=5)

tk.Button(
    toolbar,
    text="📂 Open Image",
    font=("Arial", 9, "bold"),
    bg="#E4F3EB",
    fg="#23734B",
    relief="flat",
    cursor="hand2",
    command=open_image
).pack(fill="x", padx=10, pady=5, ipady=6)

tk.Button(
    toolbar,
    text="💾 Save Image",
    font=("Arial", 9, "bold"),
    bg="#E4F3EB",
    fg="#23734B",
    relief="flat",
    cursor="hand2",
    command=save_image
).pack(fill="x", padx=10, pady=5, ipady=6)

tk.Button(
    toolbar,
    text="🗑 Clear Canvas",
    font=("Arial", 9, "bold"),
    bg="#FCE8E8",
    fg="#B83A3A",
    relief="flat",
    cursor="hand2",
    command=clear_canvas
).pack(fill="x", padx=10, pady=5, ipady=6)

# Drawing area
drawing_frame = tk.Frame(
    main_frame,
    bg=PANEL_COLOR,
    highlightbackground="#D5E2F5",
    highlightthickness=1
)
drawing_frame.pack(side="right", fill="both", expand=True)

# Canvas header
canvas_header = tk.Frame(
    drawing_frame,
    bg=PANEL_COLOR
)
canvas_header.pack(fill="x", padx=15, pady=10)

tk.Label(
    canvas_header,
    text="Drawing Canvas",
    font=("Arial", 15, "bold"),
    bg=PANEL_COLOR,
    fg=DARK_COLOR
).pack(side="left")

tool_label = tk.Label(
    canvas_header,
    text="Current Tool: Brush",
    font=("Arial", 10, "bold"),
    bg="#EAF2FF",
    fg=PRIMARY_COLOR,
    padx=10,
    pady=5
)
tool_label.pack(side="right")

# Canvas container with scrollbars
canvas_container = tk.Frame(
    drawing_frame,
    bg="#DCE6F4"
)
canvas_container.pack(
    fill="both",
    expand=True,
    padx=12,
    pady=(0, 12)
)

canvas = tk.Canvas(
    canvas_container,
    width=image_width,
    height=image_height,
    bg=CANVAS_COLOR,
    cursor="cross",
    highlightthickness=0,
    scrollregion=(0, 0, image_width, image_height)
)

horizontal_scroll = ttk.Scrollbar(
    canvas_container,
    orient="horizontal",
    command=canvas.xview
)

vertical_scroll = ttk.Scrollbar(
    canvas_container,
    orient="vertical",
    command=canvas.yview
)

canvas.configure(
    xscrollcommand=horizontal_scroll.set,
    yscrollcommand=vertical_scroll.set
)

canvas.grid(row=0, column=0, sticky="nsew")
vertical_scroll.grid(row=0, column=1, sticky="ns")
horizontal_scroll.grid(row=1, column=0, sticky="ew")

canvas_container.grid_rowconfigure(0, weight=1)
canvas_container.grid_columnconfigure(0, weight=1)

# Mouse events
canvas.bind("<Button-1>", start_drawing)
canvas.bind("<B1-Motion>", draw)
canvas.bind("<ButtonRelease-1>", stop_drawing)

# Display initial blank canvas
update_canvas_image()

# Footer
footer = tk.Label(
    root,
    text="My Paint Studio  |  Python + Tkinter + Pillow",
    font=("Arial", 9),
    bg=BG_COLOR,
    fg="#71839D"
)
footer.pack(pady=(0, 8))

# Run application
root.mainloop()
