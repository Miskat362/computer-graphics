import glfw
from OpenGL.GL import *
import numpy as np
import ctypes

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

# ── Window ────────────────────────────────────────────────────────────────────

glfw.init()
glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)

window = glfw.create_window(800, 600, "Two Rectangles", None, None)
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

# ── Rectangle 1 data (left, orange) ──────────────────────────────────────────


vertices1 = np.array([
     0.0,  0.2, 0.0,   # 0 top right
     0.0, -0.2, 0.0,   # 1 bottom right
    -0.9, -0.2, 0.0,   # 2 bottom left
    -0.9,  0.2, 0.0,   # 3 top left
], dtype=np.float32)

indices1 = np.array([
    0, 1, 3,   # triangle 1
    1, 2, 3,   # triangle 2
], dtype=np.uint32)

# ── Upload rectangle 1 to GPU ─────────────────────────────────────────────────

VAO1 = glGenVertexArrays(1)
VBO1 = glGenBuffers(1)
EBO1 = glGenBuffers(1)

glBindVertexArray(VAO1)

glBindBuffer(GL_ARRAY_BUFFER, VBO1)
glBufferData(GL_ARRAY_BUFFER, vertices1.nbytes, vertices1, GL_STATIC_DRAW)

glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, EBO1)
glBufferData(GL_ELEMENT_ARRAY_BUFFER, indices1.nbytes, indices1, GL_STATIC_DRAW)

glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 3 * 4, ctypes.c_void_p(0))
glEnableVertexAttribArray(0)

glBindVertexArray(0)

# ── Rectangle 2 data (right, sky blue) ───────────────────────────────────────


vertices2 = np.array([
     0.9,  0.2, 0.0,   # 0 top right
     0.9, -0.2, 0.0,   # 1 bottom right
     0.1, -0.2, 0.0,   # 2 bottom left
     0.1,  0.2, 0.0,   # 3 top left
], dtype=np.float32)

indices2 = np.array([
    0, 1, 3,   # triangle 1
    1, 2, 3,   # triangle 2
], dtype=np.uint32)

# ── Upload rectangle 2 to GPU ─────────────────────────────────────────────────

VAO2 = glGenVertexArrays(1)
VBO2 = glGenBuffers(1)
EBO2 = glGenBuffers(1)

glBindVertexArray(VAO2)

glBindBuffer(GL_ARRAY_BUFFER, VBO2)
glBufferData(GL_ARRAY_BUFFER, vertices2.nbytes, vertices2, GL_STATIC_DRAW)

glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, EBO2)
glBufferData(GL_ELEMENT_ARRAY_BUFFER, indices2.nbytes, indices2, GL_STATIC_DRAW)

glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 3 * 4, ctypes.c_void_p(0))
glEnableVertexAttribArray(0)

glBindVertexArray(0)




# ── Wireframe mode ────────────────────────────────────────────────────────────

glPolygonMode(GL_FRONT_AND_BACK, GL_LINE)

# ── Render loop ───────────────────────────────────────────────────────────────

while not glfw.window_should_close(window):

    if glfw.get_key(window, glfw.KEY_ESCAPE) == glfw.PRESS:
        glfw.set_window_should_close(window, True)

    glClearColor(0.15, 0.15, 0.2, 1.0)
    glClear(GL_COLOR_BUFFER_BIT)

    glUseProgram(program)

    # draw rectangle 1 — orange
    glUniform3f(color_loc, 1.0, 0.5, 0.2)
    glBindVertexArray(VAO1)
    glDrawElements(GL_TRIANGLES, 6, GL_UNSIGNED_INT, None)

    # draw rectangle 2 — sky blue
    glUniform3f(color_loc, 0.2, 0.7, 1.0)
    glBindVertexArray(VAO2)
    glDrawElements(GL_TRIANGLES, 6, GL_UNSIGNED_INT, None)

  

    glfw.swap_buffers(window)
    glfw.poll_events()

# ── Cleanup ───────────────────────────────────────────────────────────────────

glDeleteVertexArrays(1, [VAO1])
glDeleteVertexArrays(1, [VAO2])

glDeleteBuffers(1, [VBO1])
glDeleteBuffers(1, [VBO2])
glDeleteBuffers(1, [EBO1])
glDeleteBuffers(1, [EBO2])
glDeleteProgram(program)
glfw.terminate()