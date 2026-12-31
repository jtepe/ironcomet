#version 450
layout(location = 0) out vec2 uv;
const vec2 corners[6] = vec2[](
    vec2(0,0), vec2(1,0), vec2(0,1),
    vec2(0,1), vec2(1,0), vec2(1,1)
);
void main() {
    uv = corners[gl_VertexIndex];
    // Positive Vulkan viewport height: (-1,-1) is the top left.
    vec2 pixel = vec2(384,168) + uv * vec2(480,360);
    gl_Position = vec4(2.0 * pixel / vec2(1280,720) - 1.0, 0, 1);
}
