// One grey-box voxel. Per-instance data from the MultiMesh: COLOR is the material's shade, INSTANCE_CUSTOM is
// (glow, crack, heat, unused) in 0..1. State never shows by colour alone (CLAUDE.md, client standards): glow adds
// emitted brightness, crack darkens the cube (and voxels.gd shrinks it, a change of shape), heat tints only in the
// H debug view.
//
// The cut-away (plan S2-8): a cell above cut_height whose centre lies more than cut_margin towards the camera from
// the focus is discarded, so a wall between the camera and the player stops at waist height instead of hiding them.
// Display only: the server never hears of it. Engine choice: a per-fragment discard in the shader, not rebuilding the
// MultiMesh, because the camera moves every frame and the cells don't.
shader_type spatial;

uniform bool show_heat = false;
uniform bool cut_on = false;
uniform vec3 cut_focus = vec3(0.0);
uniform vec2 cut_toward = vec2(0.0, 1.0);  // Godot x and z: a unit vector from the focus towards the camera
uniform float cut_height = 1.6;
uniform float cut_margin = 0.5;

varying vec4 v_custom;
varying vec3 v_centre;

void vertex() {
	v_custom = INSTANCE_CUSTOM;
	v_centre = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;  // the instance's centre: MODEL_MATRIX holds its transform
}

void fragment() {
	if (cut_on && v_centre.y > cut_height && dot(v_centre.xz - cut_focus.xz, cut_toward) > cut_margin) {
		discard;
	}
	float glow = v_custom.x;
	float crack = v_custom.y;
	float heat = v_custom.z;
	vec3 base = COLOR.rgb * (1.0 - 0.55 * crack);
	if (show_heat) {
		base = mix(base, vec3(1.0, 0.25, 0.05), heat * 0.85);
	}
	ALBEDO = base;
	ROUGHNESS = 0.9;
	EMISSION = vec3(1.0, 0.35, 0.08) * glow * 4.0;
}
