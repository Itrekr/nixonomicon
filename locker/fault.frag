#version 440
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float intensity;
    float progress;
    float shock;
    float seed;
} ubuf;
layout(binding = 1) uniform sampler2D source;
float hash1(float x) { return fract(sin(x * 127.1 + 31.7) * 43758.5453); }
float h(float x) { return hash1(x+ubuf.seed*3.13); }
float pulse(float p,float center,float width) { return 1.0-smoothstep(0.0,width,abs(p-center)); }
void main() {
    vec2 uv=qt_TexCoord0;
    float p=ubuf.progress;
    vec2 offset=vec2(0.0);
    float seam=0.0;
    // Uneven, independently timed tears: some span a whole scanline, others
    // stop partway across. No fixed row grid and no periodic common motion.
    for(int i=0;i<14;i++) {
        float id=float(i)*19.7;
        float center=h(id+1.0);
        float height=mix(.003,.095,pow(h(id+2.0),2.3));
        float left=h(id+3.0)*.68;
        float right=min(1.05,left+.18+.85*h(id+4.0));
        if(h(id+5.0)>.55){left=-.02;right=1.02;}
        float xmask=smoothstep(left-.002,left+.002,uv.x)*(1.0-smoothstep(right-.002,right+.002,uv.x));
        float ymask=smoothstep(center-height*.5-.001,center-height*.5+.001,uv.y)*(1.0-smoothstep(center+height*.5-.001,center+height*.5+.001,uv.y));
        float onset=.035+.69*h(id+6.0), span=.08+.24*h(id+7.0);
        if(i<3){onset=.13+float(i)*.08;span=.20;}
        float life=pulse(p,onset,span);
        float dir=h(id+8.0)>.48?1.0:-1.0;
        float bend=(.7+.3*sin(p*(11.0+25.0*h(id+9.0))+id));
        offset.x+=xmask*ymask*life*dir*(.035+.23*h(id+10.0))*bend;
        offset.y+=xmask*ymask*life*(h(id+11.0)-.5)*.045;
        seam=max(seam,xmask*life*(1.0-smoothstep(.001,.003,abs(uv.y-center-height*.5))));
    }
    // A broad, one-sided sync slip crosses the image once, not as a loop.
    float split=mix(.23,.77,h(400.0))+.20*(p-.5);
    float slip=pulse(p,.25+.25*h(401.0),.19);
    offset.x+=step(split,uv.y)*slip*(h(402.0)>.5?-.085:.12);
    vec2 displaced=uv+offset*ubuf.intensity;
    // Wrap displaced scanlines instead of stretching edge pixels.
    vec4 c=texture(source,fract(displaced));
    float chroma=max(c.r,max(c.g,c.b))-min(c.r,min(c.g,c.b));
    c.rgb=mix(c.rgb,vec3(1.0)-c.rgb,ubuf.shock*(1.0-smoothstep(.04,.25,chroma)));
    vec2 grid=vec2(47.0,65.0), cell=floor(uv*grid), q=fract(uv*grid);
    float nid=cell.x+cell.y*47.0;
    float fragment=step(.973,h(nid+115.0));
    float life=pulse(p,h(nid+211.0),.08+.20*h(nid+212.0));
    float dash=fragment*step(.79,q.y)*step(q.x,.7)*life;
    vec3 neutral=mix(vec3(.83),vec3(.16),step(.5,dot(c.rgb,vec3(.333333))));
    vec3 accent=mix(neutral,vec3(.929,.482,.169),step(.80,h(nid+87.0)));
    c.rgb=mix(c.rgb,accent,max(dash*.85,seam*.4)*ubuf.intensity);
    fragColor=c*ubuf.qt_Opacity;
}
