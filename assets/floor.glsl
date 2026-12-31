out vec4 color;
float line(vec2 p,vec2 deriv){
    vec2 g=abs(fract(p-.5)-.5)/deriv;
    return 1.-smoothstep(.05,1.10,min(g.x,g.y));
}
vec3 stage(int pass,vec3 p,vec3 ray,vec2 occ,vec3 axes,float minor,float major,float fade){
    float y=gl_FragCoord.y/size.y;
    float ao=occ.r;
    float tint=.045*(1.-y);
    vec3 base=vec3(.199,.205,.222)+tint;
    vec3 grid=vec3(.106,.11,.127);
    float strength=1.;
    if(pass==0){base=vec3(.078,.099,.131)+tint;grid=vec3(.27,.35,.44);}
    if(pass==1){base+=.034;}
    if(pass==2){base=vec3(.262,.271,.292)+tint;}
    if(pass==3){
        vec3 sky=mix(vec3(.21,.26,.36),vec3(.59,.66,.75),1.-y);
        float f=exp(-.065*dot(p.xy,p.xy));
        base=sky+f*vec3(.19,.184,.147);
        base*=mix(vec3(.51,.55,.65),white,occ.g);
        grid=vec3(.82,.88,.92);strength=.34;
    }
    if(pass==4||pass==9){base=vec3(.078,.082,.105)+tint;grid=vec3(.25,.26,.3);}
    if(pass==5){
        float z=dot(p-eye,forwardDir);
        base=vec3(.035+.22*fade*sat(.53+(distanceToTarget-z)*.30));strength=.20;ao=1.;
    }
    if(pass==6)return vec3(0);
    if(pass==7){
        base=vec3(.81+y*.12);grid=vec3(.53);strength=.28;
        ao=pow(ao,1.65);
    }
    if(pass==8){base=vec3(.132,.14,.17)+tint;grid=vec3(.33,.36,.44);}
    if(pass==10){base=vec3(.105,.083,.129)+tint;grid=vec3(.42,.35,.46);}
    if(pass==11){base=vec3(.013,.039,.068)+.3*tint;grid=vec3(.09,.53,.65);}
    base=mix(base,grid,fade*(minor*.32+major*.58)*strength);
    base=mix(base,vec3(.82,.176,.238),axes.x*fade*.84*strength);
    base=mix(base,vec3(.30,.69,.158),axes.y*fade*.84*strength);
    base=mix(base,vec3(.18,.44,.93),axes.z*strength*.65);
    return base*mix(1.,ao,pass==7?1.:.80);
}
void main(){
    vec2 nd=(2.*gl_FragCoord.xy-size)/size.y;
    vec3 ray=forwardDir+zoom*(rightDir*nd.x+upDir*nd.y);
    float d=-eye.z/min(-.0001,ray.z);
    vec3 p=eye+ray*d;
    vec2 deriv=max(fwidth(p.xy),vec2(.000001));
    float fade=exp(-.047*length(p.xy))*smoothstep(0.,.08,-ray.z);
    float minor=line(p.xy*5.,deriv*5.)*(1.-smoothstep(.033,.13,max(deriv.x,deriv.y)));
    float major=line(p.xy,deriv);
    vec2 ax=1.-smoothstep(vec2(.22),vec2(1.38),abs(p.yx)/deriv.yx);
    float az=(1.-smoothstep(.15,1.15,abs(nd.x)*size.y*.5))*
             smoothstep(-.49,-.37,nd.y)*(1.-smoothstep(.52,1.,nd.y));
    vec3 axes=vec3(ax,az);
    vec2 occ=texture(shadowMap,p.xy/6.+.5).rg;
    occ=mix(occ,vec2(1.),smoothstep(2.47,2.99,max(abs(p.x),abs(p.y))));
    vec3 a=stage(passA,p,ray,occ,axes,minor,major,fade);
    vec3 b=stage(passB,p,ray,occ,axes,minor,major,fade);
    color=vec4(finish(mix(a,b,sweep())),1);
}
