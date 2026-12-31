#version 450
layout(location=0) in vec4 dest;
layout(location=1) in vec4 source;
layout(location=2) in vec4 tint;
layout(location=3) in float layer;
layout(location=0) out vec2 texel;
layout(location=1) flat out vec4 color;
layout(location=2) flat out float lit;
const vec2 corner[6] = vec2[](vec2(0,0),vec2(1,0),vec2(0,1),
                              vec2(0,1),vec2(1,0),vec2(1,1));
void main() {
    vec2 uv = corner[gl_VertexIndex];
    vec2 pixel = dest.xy + uv * dest.zw;
    gl_Position = vec4(pixel / vec2(640,360) - 1.0, 0, 1);
    texel = source.xy + uv * source.zw;
    color = tint;
    // Only scenery, obstacles and ships receive the local point light.
    lit = float(layer >= 1.0 && layer <= 3.0);
}
