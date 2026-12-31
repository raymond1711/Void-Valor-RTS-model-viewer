shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, unshaded;
instance uniform float camouflage_amount : hint_range(0.0, 1.0) = 0.0;
void fragment() {
 float edge = pow(1.0 - abs(dot(normalize(NORMAL), normalize(VIEW))), 2.5);
 float bands = sin(VERTEX.y * 45.0 + TIME * 1.8) * 0.5 + 0.5;
 ALBEDO = mix(vec3(0.18, 0.24, 0.22), vec3(0.55, 0.65, 0.62), edge);
 ALPHA = camouflage_amount * (0.28 + 0.16 * bands + 0.35 * edge);
}
