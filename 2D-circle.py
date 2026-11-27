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

def setup_circle(cx, cy, radius, segments=30):
    # Generating coordinates of center and the points on the circumference
    vertices = [cx, cy, 0.0]
    for i in range(segments + 1):
        angle = 2.0 * math.pi * i / segments
        x = cx + radius * math.cos(angle)
        y = cy + radius * math.sin(angle)
        vertices.extend([x, y, 0.0])
        
    return np.array(vertices, dtype=np.float32)

# ── Window ────────────────────────────────────────────────────────────────────

glfw.init()
glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)

window = glfw.create_window(800, 600, "Single Circle", None, None)
glfw.make_context_current(window)

# ── Compile shaders ───────────────────────────────────────────────────────────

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

# ── Circle data (centered, orange) ────────────────────────────────────────────

vertices = setup_circle(cx=0.0, cy=0.0, radius=0.5, segments=30)
vertex_count = len(vertices) // 3

# ── Upload circle to GPU ──────────────────────────────────────────────────────

VAO = glGenVertexArrays(1)
VBO = glGenBuffers(1)

glBindVertexArray(VAO)

glBindBuffer(GL_ARRAY_BUFFER, VBO)
glBufferData(GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL_STATIC_DRAW)

glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 3 * 4, ctypes.c_void_p(0))
glEnableVertexAttribArray(0)

glBindVertexArray(0)

# ── Wireframe mode (Comment out to fill the circle with solid color) ──────────

glPolygonMode(GL_FRONT_AND_BACK, GL_LINE)

# ── Render loop ───────────────────────────────────────────────────────────────

while not glfw.window_should_close(window):

    if glfw.get_key(window, glfw.KEY_ESCAPE) == glfw.PRESS:
        glfw.set_window_should_close(window, True)

    glClearColor(0.15, 0.15, 0.2, 1.0)
    glClear(GL_COLOR_BUFFER_BIT)

    glUseProgram(program)

    # draw circle — orange
    glUniform3f(color_loc, 1.0, 0.5, 0.2)
    glBindVertexArray(VAO)
    glDrawArrays(GL_TRIANGLE_FAN, 0, vertex_count)

    glfw.swap_buffers(window)
    glfw.poll_events()

# ── Cleanup ───────────────────────────────────────────────────────────────────

glDeleteVertexArrays(1, [VAO])
glDeleteBuffers(1, [VBO])
glDeleteProgram(program)
glfw.terminate()
