import glfw
from OpenGL.GL import *
import numpy as np
import ctypes



VERTEX_SHADER = """
#version 330 core
layout (location = 0) in vec3 aPos;
uniform mat4 transform;
void main()
{
    gl_Position = transform * vec4(aPos, 1.0);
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

# Transformation matrices 

def identity():
    return np.identity(4, dtype=np.float32)


def translate(tx, ty):
    #  | 1  0  0  tx |
    #  | 0  1  0  ty |
    #  | 0  0  1  0  |
    #  | 0  0  0  1  |
    m = identity()
    m[0, 3] = tx
    m[1, 3] = ty
    return m


def scale(sx, sy):
    #  | sx 0  0  0 |
    #  | 0  sy 0  0 |
    #  | 0  0  1  0 |
    #  | 0  0  0  1 |
    m = identity()
    m[0, 0] = sx
    m[1, 1] = sy
    return m


def rotate(angle_deg):
    #  | cos  -sin  0  0 |
    #  | sin   cos  0  0 |
    #  |  0     0   1  0 |
    #  |  0     0   0  1 |
    a = np.radians(angle_deg)
    c, s = np.cos(a), np.sin(a)
    m = identity()
    m[0, 0] = c
    m[0, 1] = -s
    m[1, 0] = s
    m[1, 1] = c
    return m

# Window

glfw.init()
glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)

window = glfw.create_window(800, 800, "Composite Transformation", None, None)
glfw.make_context_current(window)

# Compile shaders 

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
transform_loc = glGetUniformLocation(program, "transform")

# ── Rectangle data (centred on the origin) 

vertices = np.array([
     0.3,  0.2, 0.0,   # 0 top right
     0.3, -0.2, 0.0,   # 1 bottom right
    -0.3, -0.2, 0.0,   # 2 bottom left
    -0.3,  0.2, 0.0,   # 3 top left
], dtype=np.float32)

indices = np.array([
    0, 1, 3,   # triangle 1
    1, 2, 3,   # triangle 2
], dtype=np.uint32)

# Upload rectangle to GPU 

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

# ── Wireframe mode 

glPolygonMode(GL_FRONT_AND_BACK, GL_LINE)

# ── Keyboard: build the composite matrix 

transform = identity()   
steps = []               

def on_key(window, key, scancode, action, mods):
    # runs once per key press (not every frame)
    global transform
    if action != glfw.PRESS:
        return

    if key == glfw.KEY_1:
        new, name = translate(0.3, 0.0), "Translate(0.3, 0)"
    elif key == glfw.KEY_2:
        new, name = rotate(30), "Rotate(30)"
    elif key == glfw.KEY_3:
        new, name = scale(0.8, 0.8), "Scale(0.8)"
    elif key == glfw.KEY_0:
        transform = identity()
        steps.clear()
        print("\nReset\n")
        return
    else:
        return

    
    transform = new @ transform
    steps.append(name)

    print("Steps applied:", " -> ".join(steps))
    print("Composite matrix:\n", np.round(transform, 2), "\n")


glfw.set_key_callback(window, on_key)

# ── Render loop 

while not glfw.window_should_close(window):

    if glfw.get_key(window, glfw.KEY_ESCAPE) == glfw.PRESS:
        glfw.set_window_should_close(window, True)

    glClearColor(0.15, 0.15, 0.2, 1.0)
    glClear(GL_COLOR_BUFFER_BIT)

    glUseProgram(program)

    glUniformMatrix4fv(transform_loc, 1, GL_TRUE, transform)

    glUniform3f(color_loc, 1.0, 0.5, 0.2)
    glBindVertexArray(VAO)
    glDrawElements(GL_TRIANGLES, 6, GL_UNSIGNED_INT, None)

    glfw.swap_buffers(window)
    glfw.poll_events()


glDeleteVertexArrays(1, [VAO])
glDeleteBuffers(1, [VBO])
glDeleteBuffers(1, [EBO])
glDeleteProgram(program)
glfw.terminate()
