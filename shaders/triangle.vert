#version 450
// Positive viewport height maps negative NDC Y to the top of the capture.
const vec2 positions[3] = vec2[](
    vec2(0.0, -0.80), vec2(-0.58, 0.74), vec2(0.58, 0.74)
);
const vec3 colors[3] = vec3[](
    vec3(1.0, 0.16, 0.39), vec3(0.04, 0.91, 1.0), vec3(1.0, 0.73, 0.08)
);
layout(location = 0) out vec3 color;
void main() {
    gl_Position = vec4(positions[gl_VertexIndex], 0.0, 1.0);
    color = colors[gl_VertexIndex];
}
