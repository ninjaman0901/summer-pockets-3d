// The five fixed wall lights and the still pool occur only in the side
// chamber. This is a local pigment pass; no screen read, TIME or new lights.
if (p.x > -287.0 && p.x < -265.0 && p.y > 6.62 && p.y < 14.40 && p.z > 157.20 && p.z < 168.92) {
    vec3 cdl0 = p - vec3(-283.711, 11.409, 162.223);
    vec3 cdl1 = p - vec3(-280.506, 11.027, 161.470);
    vec3 cdl2 = p - vec3(-276.707, 10.498, 161.110);
    vec3 cdl3 = p - vec3(-272.649,  9.994, 161.445);
    vec3 cdl4 = p - vec3(-268.700,  9.489, 162.427);
    float cd_d2 = min(min(dot(cdl0,cdl0),dot(cdl1,cdl1)), min(dot(cdl2,cdl2),min(dot(cdl3,cdl3),dot(cdl4,cdl4))));
    float cd_lens = exp(-cd_d2 * 1.58) + 0.28 * exp(-cd_d2 * 0.48);
    EMISSION += vec3(0.089,0.046,0.016) * cd_lens * (0.70 + 2.8 * c.r);
    // Exact 7 m horizontal triangles and the small authored reflection flecks
    // 6-11 mm above them. Do not recolor the stone bank, shore, or ground.
    bool cd_surface = abs(p.y - 7.0) < 0.0016 && n.y > 0.9999 && lin_col.b > lin_col.r;
    bool cd_broken = p.y > 7.005 && p.y < 7.012 && abs(n.y) > 0.9999;
    if ((cd_surface || cd_broken) && p.z > 163.90 && p.z < 167.92 && p.x > -281.94 && p.x < -269.76) {
        vec3 cd_eye = normalize(CAMERA_POSITION_WORLD - p);
        float cd_rim = pow(1.0 - clamp(abs(cd_eye.y),0.0,1.0), 2.2);
        float cd_fine = ink(p.xz * vec2(14.1,2.5) + vec2(0.19,1.2));
        float cd_wide = ink(p.xz * vec2(3.7,0.72));
        float cd_weight = smoothstep(0.026,0.058,lin_col.g);
        float cd_crest = smoothstep(0.51,0.87,cd_fine*0.68 + cd_wide*0.32);
        float cd_x = p.x + (cd_fine - 0.5)*0.21;
        float cd_delta = min(abs(cd_x+280.506), min(abs(cd_x+276.707),abs(cd_x+272.649)));
        float cd_gold = exp(-cd_delta*cd_delta*5.1)*(0.13 + 0.78*cd_crest);
        vec3 cd_water = mix(vec3(0.004,0.010,0.014),vec3(0.014,0.033,0.038),cd_weight);
        cd_water *= 0.72 + 0.34*cd_fine + 0.28*cd_wide;
        cd_water += vec3(0.015,0.027,0.033) * (cd_rim + 0.42*cd_crest);
        cd_water += vec3(0.119,0.065,0.026) * cd_gold;
        if (cd_broken) {
            cd_water += vec3(0.148,0.086,0.039) * (0.23 + cd_fine) * smoothstep(0.036,0.19,lin_col.r);
        }
        ALBEDO = lin_col * 0.41;
        EMISSION = cd_water;
        lamp_weight = vec3(0.16);
        ROUGHNESS = 0.36;
    }
}
