import glfw
from OpenGL.GL import *
import numpy as np
import ctypes
import math

VERTEX_SHADER = """
#version 330 core
layout (location = 0) in vec3 aPos;
void main()
{
    gl_Position = vec4(aPos, 1.0);
}
"""

FRAGMENT_SHADER = """
#version 330 core
out vec4 FragColor;
uniform vec3 color;
void main()
{
    FragColor = vec4(color, 1.0);
}
"""

# ── Window Setup ──────────────────────────────────────────────────────────────
glfw.init()
glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)

window = glfw.create_window(800, 600, "OpenGL 2D Car", None, None)
glfw.make_context_current(window)

# ── Compile Shaders ───────────────────────────────────────────────────────────
vs = glCreateShader(GL_VERTEX_SHADER)
glShaderSource(vs, VERTEX_SHADER)
glCompileShader(vs)

fs = glCreateShader(GL_FRAGMENT_SHADER)
glShaderSource(fs, FRAGMENT_SHADER)
glCompileShader(fs)

program = glCreateProgram()
glAttachShader(program, vs)
glAttachShader(program, fs)
glLinkProgram(program)

glDeleteShader(vs)
glDeleteShader(fs)

color_loc = glGetUniformLocation(program, "color")

# ── Helper Function to Setup Rectangle ────────────────────────────────────────
def setup_rectangle(x, y, width, height):
    # Cordinates of four vertices
    vertices = np.array([
        x + width,  y + height, 0.0,  # Top Right
        x + width,  y,          0.0,  # Bottom Right
        x,          y,          0.0,  # Bottom Left
        x,          y + height, 0.0   # Top Left
    ], dtype=np.float32)

    indices = np.array([
        0, 1, 3,  # Triangle 1
        1, 2, 3   # Triangle 2
    ], dtype=np.uint32)

    VAO = glGenVertexArrays(1)
    VBO = glGenBuffers(1)
    EBO = glGenBuffers(1)

    glBindVertexArray(VAO)
    glBindBuffer(GL_ARRAY_BUFFER, VBO)
    glBufferData(GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL_STATIC_DRAW)
    
    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, EBO)
    glBufferData(GL_ELEMENT_ARRAY_BUFFER, indices.nbytes, indices, GL_STATIC_DRAW)

    glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 3 * 4, ctypes.c_void_p(0))
    glEnableVertexAttribArray(0)
    glBindVertexArray(0)
    
    return VAO

# ── Helper Function to Setup Circle ───────────────────────────────────────────
def setup_circle(cx, cy, radius, segments=30):
    # Generating coordinates of center and the points on the circumference
    vertices = [cx, cy, 0.0]
    for i in range(segments + 1):
        angle = 2.0 * math.pi * i / segments
        x = cx + radius * math.cos(angle)
        y = cy + radius * math.sin(angle)
        vertices.extend([x, y, 0.0])
        
    vertices = np.array(vertices, dtype=np.float32)

    VAO = glGenVertexArrays(1)
    VBO = glGenBuffers(1)

    glBindVertexArray(VAO)
    glBindBuffer(GL_ARRAY_BUFFER, VBO)
    glBufferData(GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL_STATIC_DRAW)

    glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 3 * 4, ctypes.c_void_p(0))
    glEnableVertexAttribArray(0)
    glBindVertexArray(0)
    
    return VAO, segments + 2  # Returning the total number of vertices

# ── Create Car Components ─────────────────────────────────────────────────────
# 1. The lower big part of the car (Chassis): x=-0.6, y=-0.1, width=1.2, height=0.3
car_body_lower = setup_rectangle(-0.6, -0.1, 1.2, 0.3)

# 2. The upper small part of the car (Cabin): x=-0.3, y=0.2, width=0.6, height=0.2
car_body_upper = setup_rectangle(-0.3, 0.2, 0.6, 0.2)

# 3. The back wheel: center=(-0.35, -0.1), radius=0.15
wheel_back, total_points_back = setup_circle(-0.35, -0.1, 0.15)

# 4. The front wheel: center=(0.35, -0.1), radius=0.15
wheel_front, total_points_front = setup_circle(0.35, -0.1, 0.15)

# ── Wireframe mode ────────────────────────────────────────────────────────────
glPolygonMode(GL_FRONT_AND_BACK, GL_LINE)

# ── Render Loop ───────────────────────────────────────────────────────────────
while not glfw.window_should_close(window):
    if glfw.get_key(window, glfw.KEY_ESCAPE) == glfw.PRESS:
        glfw.set_window_should_close(window, True)

    glClearColor(0.15, 0.15, 0.2, 1.0)
    glClear(GL_COLOR_BUFFER_BIT)

    glUseProgram(program)

    # ── 1. Car Body (Orange color) ──
    glUniform3f(color_loc, 1.0, 0.5, 0.2)
    
    # Lower part draw
    glBindVertexArray(car_body_lower)
    glDrawElements(GL_TRIANGLES, 6, GL_UNSIGNED_INT, None)
    
    # Upper part draw
    glBindVertexArray(car_body_upper)
    glDrawElements(GL_TRIANGLES, 6, GL_UNSIGNED_INT, None)

    # ── 2. Car Wheels (Sky blue color) ──
    glUniform3f(color_loc, 0.2, 0.7, 1.0)
    
    # Back wheel draw
    glBindVertexArray(wheel_back)
    glDrawArrays(GL_TRIANGLE_FAN, 0, total_points_back)
    
    # Front wheel draw
    glBindVertexArray(wheel_front)
    glDrawArrays(GL_TRIANGLE_FAN, 0, total_points_front)

    glfw.swap_buffers(window)
    glfw.poll_events()

# ── Cleanup ───────────────────────────────────────────────────────────────────
glDeleteProgram(program)
glfw.terminate()


#             [Upper Cabin]
#             (-0.3, 0.4) ────── (0.3, 0.4)
#                 │                  │
#   (0.2 height)  │                  │
#                 │                  │
#  ────────┬───────┴──────────────────┴───────┬───────
#         │       (-0.3, 0.2)        (0.3, 0.2)       │
#         │                                           │ (0.3 height)
#         │               [Lower Chassis]             │
#  ────────┴───────┬──────────────────┬───────┴───────
# (-0.6, -0.1)   │                  │     (0.6, -0.1)
#             ( O )               ( O )
#         Back Wheel          Front Wheel
#         Center: (-0.35, -0.1) Center: (0.35, -0.1)
