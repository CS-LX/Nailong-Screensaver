in vec3 P,N;
in vec2 UV,light;
noperspective in vec3 bary;
uniform sampler2D albedoMap, normalMap, checker;
out vec4 color;
vec3 worldNormal(vec3 n){
    vec3 px=dFdx(P),py=dFdy(P);
    vec2 tx=dFdx(UV),ty=dFdy(UV);
    vec3 a=cross(py,n),b=cross(n,px);
    vec3 t=a*tx.x+b*ty.x,bt=a*tx.y+b*ty.y;
    float f=inversesqrt(max(1e-15,max(dot(t,t),dot(bt,bt))));
    vec3 m=texture(normalMap,UV).xyz*2.-1.;
    return normalize(n*m.z+f*(t*m.x+bt*m.y));
}
vec3 studio(vec3 r){
    float horizon=1.-smoothstep(-.16,.02,r.z);
    vec3 env=mix(vec3(.045,.04,.12),vec3(.46,.64,.94),smoothstep(.02,.87,r.z));
    env=mix(env,vec3(.22,.18,.28)+.26*(-r.z),horizon);
    env+=vec3(1.,.6,.31)*smoothstep(.88,.985,dot(r,normalize(vec3(-.91,-.52,.59))));
    env+=vec3(.52,.74,1.)*smoothstep(.79,.92,r.y)*smoothstep(-.24,.18,r.z);
    env+=vec3(.95,.88,.84)*(1.-smoothstep(.19,.26,abs(r.x-.41)))*
         smoothstep(.03,.125,r.z)*(1.-smoothstep(.6,.69,r.z))*step(r.y,0.);
    return env;
}
vec3 stage(int mode,vec3 n,vec3 v,vec3 albedo,float edge,vec3 checks){
    float facing=sat(dot(n,v)),rim=pow(1.-facing,3.);
    float ao=light.x;
    float nl=dot(n,key);
    float fill=sat(dot(n,normalize(vec3(1.,-.3,.38))));
    float spot=pow(sat(dot(n,normalize(v+key))),42.);
    float shade=.62+.25*nl+.075*n.z+.07*fill;
    if(mode==0){
        vec3 skin=vec3(.077,.113,.164)*(.72+shade*.7);
        return mix(skin,vec3(.56,.79,.97)*(.59+.45*facing),edge)*(.77+ao*.23)+rim*vec3(.04,.17,.26);
    }
    if(mode==1){
        float clay=.60+.31*nl+.09*n.z+.041*fill+.085*spot;
        return (vec3(.98,.989,1.)*clay+vec3(.129,.143,.162)*rim)*pow(ao,.63);
    }
    if(mode==2)return albedo*(.80+.20*dot(n,normalize(v+vec3(-.3,0,.65))))*(.7+.3*ao)+.033*spot;
    if(mode==3){
        vec3 pigment=pow(max(albedo,vec3(.001)),vec3(2.2));
        float sunlight=sat((nl+.085)/1.085)*light.y;
        vec3 irradiance=vec3(.37,.413,.54)*(.72+.28*n.z)+vec3(1.25,1.14,.977)*sunlight;
        irradiance+=vec3(.24,.163,.105)*sat(-n.z)+vec3(.14,.208,.34)*fill;
        vec3 reflection=studio(reflect(-v,n));
        vec3 col=pigment*irradiance*pow(ao,1.25);
        float gloss=1.-smoothstep(.10,.34,albedo.r);
        col+=(.012+.21*rim+.15*gloss)*reflection*ao;
        col+=vec3(1.,.93,.82)*(.069+.43*gloss)*spot*light.y;
        col+=vec3(.65,.81,1.)*pow(sat(dot(n,normalize(vec3(.4,.86,.54)))),6.)*(.26+.5*rim);
        col+=vec3(1.,.49,.127)*rim*sat(-n.x)*.41;
        return pow(col/(.95+.18*col),vec3(1./2.2));
    }
    if(mode==4)return .5+.5*vec3(dot(n,rightDir),dot(n,upDir),-dot(n,forwardDir));
    if(mode==5)return vec3(sat(.53+.54*(distanceToTarget-dot(P-eye,forwardDir))));
    if(mode==6)return vec3(0);
    if(mode==7)return vec3(pow(ao,2.2)*.98);
    if(mode==8)return checks*(.76+.32*shade)*ao;
    if(mode==9)return vec3(.5+.5*P.x,.50+P.y,P.z*.5);
    if(mode==10){
        vec3 r=reflect(-v,n);
        vec3 interference=.60+.40*cos(vec3(.3,2.3,4.7)+facing*7.6+1.1*n.z);
        return (studio(r)*(.59+.64*interference)+interference*.12+.13*rim)*ao;
    }
    float contour=abs(fract(P.z*30.-seconds*.56)-.5);
    float scan=1.-smoothstep(.018,.11,contour);
    float wave=exp(-68.*sq(P.z-(1.+1.06*sin(seconds*1.34))));
    vec3 rgb=vec3(.024,.12,.203)+vec3(.08,.72,.92)*(.78*rim+.12*edge+.49*scan+.18*shade);
    return rgb+vec3(.36,.99,1.)*(.68*wave+.15*scan*wave);
}
void main(){
    vec3 fw=max(fwidth(bary),vec3(.00001));
    vec3 dist=bary/fw;
    float edge=1.-smoothstep(.10,.91,min(dist.x,min(dist.y,dist.z)));
    vec3 n=worldNormal(normalize(N)),v=normalize(eye-P);
    vec3 base=texture(albedoMap,UV).rgb,checks=texture(checker,UV).rgb;
    vec3 a=stage(passA,n,v,base,edge,checks);
    vec3 b=stage(passB,n,v,base,edge,checks);
    color=vec4(finish(mix(a,b,sweep())),1);
}
