shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
// Only the actual earth profiles. The concrete pool wall is a separate mesh
// and deliberately keeps its own diamond panels, foot and coping.
#include "res://lighting/summer_ground.gdshaderinc"
#include "res://lighting/home_approaches.gdshaderinc"
varying vec3 land_world;
varying vec3 land_normal;
void vertex(){
    land_world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    land_normal=normalize(MODEL_NORMAL_MATRIX*NORMAL);
}
void fragment(){
    if(!FRONT_FACING) NORMAL=-NORMAL;
    float exposure=0.;
    ALBEDO=school_earth(land_world,land_normal,exposure);
    ALBEDO=home_soil(land_world,land_normal,ALBEDO);
    EMISSION=ALBEDO*(.019+.041*exposure);
    ROUGHNESS=.99;
}
