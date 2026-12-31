#version 450
layout(set=0,binding=0) uniform sampler2D atlas;
layout(push_constant) uniform Lighting { vec4 light; };
layout(location=0) in vec2 texel;
layout(location=1) flat in vec4 color;
layout(location=2) flat in float lit;
layout(location=0) out vec4 result;
void main() {
    result = texture(atlas, texel / vec2(textureSize(atlas,0))) * color;
    vec2 delta = (gl_FragCoord.xy - light.xy) / max(light.z, 1.0);
    float falloff = max(0.0, 1.0 - dot(delta,delta));
    result.rgb += vec3(0.14,0.65,1.0) * lit * light.w * falloff * falloff;
}
