#version 330
uniform vec2 size;
uniform vec3 eye, rightDir, upDir, forwardDir;
uniform float zoom, phase, seconds, distanceToTarget;
uniform int passA, passB;
uniform sampler2D shadowMap;
const vec3 key=vec3(-.426,-.382,.820);
const vec3 white=vec3(1);
float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
float sweep(){
    vec2 uv=gl_FragCoord.xy/size;
    float coord=.50+(uv.x-.5)*min(1.4,size.x/size.y*.76)+(uv.y-.5)*.29;
    if((passA&1)==1)coord=1.-coord;
    return mix(smoothstep(-.33,.33,phase*2.5-.75-coord),smoothstep(.08,.92,phase),.28);
}
vec3 finish(vec3 rgb){
    vec2 q=gl_FragCoord.xy/size-.5;
    return rgb*(1.-.29*dot(q,q));
}
