#version 330
uniform vec2 size;
uniform vec3 eye, rightDir, upDir, forwardDir;
uniform float zoom;
in vec3 position,normal;
in vec2 uv,lighting;
out vec3 P,N;
out vec2 UV,light;
noperspective out vec3 bary;
void main(){
    vec3 v=position-eye;
    float z=dot(v,forwardDir);
    gl_Position=vec4(dot(v,rightDir)*size.y/size.x/zoom,dot(v,upDir)/zoom,z*1.002-.2002,z);
    P=position;N=normal;UV=uv;light=lighting;
    bary=vec3(gl_VertexID%3==0,gl_VertexID%3==1,gl_VertexID%3==2);
}
