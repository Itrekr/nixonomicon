// The desktop eye's actual 264 × 172 geometry. Only pigment changes in a fault.
function limit(v,a,b){return Math.max(a,Math.min(b,v))}
function rnd(i,j){var n=Math.sin(i*127.1+j*311.7)*43758.5453;return n-Math.floor(n)}
function mix(a,b,t){return a+(b-a)*t}
function ease(t){t=limit(t,0,1);return t*t*(3-2*t)}
function faultProgress(f){return 1-limit(f,0,1)}
function faultAperture(f){if(f<=0)return 0;var p=faultProgress(f);return ease(p/.075)*ease((1-p)/.22)}
function faultEnergy(f){return f>0?Math.pow(f,.68)*ease(faultProgress(f)/.035):0}
// One short contrast reversal, not a series of flashes.
function shockPulse(f){var p=faultProgress(f);return f>0?ease(p/.025)*(1-ease((p-.065)/.07))*.98:0}
function eyePath(c,a){var h=86*a,y=16*(1-a);c.beginPath();c.moveTo(-132,0);c.bezierCurveTo(-47,y-h,47,y-h,132,0);if(a>0){c.bezierCurveTo(47,y+h,-47,y+h,-132,0);c.closePath()}}
function disc(c,r,fill,stroke,width){c.beginPath();c.arc(0,0,r,0,Math.PI*2);if(fill){c.fillStyle=fill;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=width||1;c.stroke()}}
function eyeTone(a,b,dark,phase){ if(phase!=="dawn"&&phase!=="dusk")return dark?b:a;var overrides={"#ededeb|#111111": "#30313e", "#e7e7e4|#1c1c1c": "#57515e", "#c7c7c4|#252525": "#81747c", "#e9e9e7|#111111": "#35343f", "#ffffff88|#25252500": "#b6a2af18", "#ffffff00|#11111100": "#7d738900", "#ececea|#222222": "#41404a", "#202021|#c6c6c1": "#ded8d9", "#797978|#92928e": "#aaa1ad", "#b8b8b5|#494947": "#68616e", "#f7f7f5|#d0d0ca": "#e7dfe0", "#d0d0ce|#343432": "#6c6374", "#c2c2bf|#292928": "#5c5566", "#a5a5a2|#292928": "#51495c", "#898987|#20201f": "#423d50", "#5d5d5c|#20201f": "#353344", "#414142|#181817": "#272735", "#303031|#151514": "#25232f", "#1c1c1d|#101010": "#191923", "#19191a|#0e0e0e": "#16151d", "#0b0b0c|#080808": "#0c0c13", "#d4d4d1|#242423": "#4b4651", "#fafaf8|#30302e": "#58515f", "#e4e4e0|#252524": "#403c48", "#cacac6|#222221": "#35313c", "#f4f4f1|#262625": "#46404c", "#f8f8f6|#4b4b47": "#827684", "#a4a4a1|#393937": "#635a68", "#f3f3f0|#242423": "#4a444f", "#e9e9e6|#222221": "#3d3945", "#d1d1ce|#20201f": "#312e38", "#9a9a97|#454542": "#736977", "#efefec|#b7b7b0": "#c9c4c6", "#efefec|#deded7": "#eee7e3", "#efefec|#babbb5": "#c9c2c5", "#202021|#292a29": "#292631", "#202021|#111211": "#19171e", "#e9e9e5|#73746f": "#9b909c", "#e4e4df|#a0a09a": "#c2b8c2", "#eaeae6|#121312": "#211c27", "#eaeae6|#747670": "#a49aa8", "#202021|#0b0c0b": "#100e15", "#202021|#b8b8b1": "#d4cbd0"};if(overrides[a+"|"+b])return overrides[a+"|"+b];var out="#";for(var i=1;i<a.length;i+=2){var j=(i-1)/2,x=parseInt(a.slice(i,i+2),16),y=parseInt(b.slice(i,i+2),16);out+=("0"+Math.max(0,Math.min(255,Math.round(x+(y-x)*.86+[5,-2,7][j]))).toString(16)).slice(-2)}return out;}
function drawEye(c,cx,cy,unit,a,phase,t,dark,orange,colourPhase){
    a=limit(a,0,1);if(a<.012)a=0;
    var blend=(colourPhase==='dawn'||colourPhase==='dusk') ? .87:(dark?1:0);
    c.save();c.translate(cx,cy);c.scale(unit,unit);c.lineJoin='round';c.lineCap='round';
    if(a>0){eyePath(c,a);c.save();c.clip();
        var sclera='#ed7b2b';
        if(!orange){sclera=c.createLinearGradient(0,-65,0,65);sclera.addColorStop(0,eyeTone('#efefec','#b7b7b0',dark,colourPhase));sclera.addColorStop(.46,eyeTone('#efefec','#deded7',dark,colourPhase));sclera.addColorStop(1,eyeTone('#efefec','#babbb5',dark,colourPhase))}
        c.fillStyle=sclera;c.fillRect(-132,-100,264,200);
        disc(c,52,eyeTone('#202021','#292a29',dark,colourPhase),eyeTone('#202021','#111211',dark,colourPhase),mix(.8,2.4,blend));
        disc(c,42,null,eyeTone('#e9e9e5','#73746f',dark,colourPhase),1.3);
        for(var i=0;i<12;i++){var z=i*Math.PI/6+t*.10+phase*.07;c.beginPath();c.arc(0,0,37,z+.07,z+.31);c.strokeStyle=eyeTone('#e4e4df','#a0a09a',dark,colourPhase);c.lineWidth=1.7;c.stroke()}
        c.beginPath();c.moveTo(0,-26);c.lineTo(19,0);c.lineTo(0,26);c.lineTo(-19,0);c.closePath();
        c.fillStyle=eyeTone('#eaeae6','#121312',dark,colourPhase);c.fill();c.strokeStyle=eyeTone('#eaeae6','#747670',dark,colourPhase);c.lineWidth=1.3;c.stroke();
        disc(c,mix(8,15,blend),eyeTone('#202021','#0b0c0b',dark,colourPhase));c.restore();
    }
    eyePath(c,a);c.strokeStyle=eyeTone('#202021','#b8b8b1',dark,colourPhase);c.lineWidth=mix(3.6,2.6,blend);c.stroke();c.restore()
}
function drawFaultEye(c,cx,cy,unit,f,dark,colourPhase,phase,t){if(f<=0)return;var a=faultAperture(f);if(a<.012)return;drawEye(c,cx,cy,unit,a,phase||0,t||0,dark,true,colourPhase)}
// Each failed attempt gets its own spatial seed. Irregular tears travel at
// independent times; their geometry is stable inside each burst.
function faultSlices(w,h,f,seed){
    var list=[],p=faultProgress(f),energy=faultEnergy(f);seed=seed||0;
    if(energy<.015)return list;
    function hsh(i,j){return rnd(i+seed*3.13,j)}
    function pulse(p,c,r){return 1-ease(Math.abs(p-c)/r)}
    function tear(x,y,bw,bh,dx,dy){
        x=Math.floor(x);y=Math.floor(y);bw=Math.floor(bw);bh=Math.floor(bh);
        var sx=((x+Math.round(dx))%w+w)%w,sy=limit(y+Math.round(dy),0,h-bh);
        var first=Math.min(bw,w-sx);
        if(first>0)list.push({sx:sx,sy:sy,x:x,y:y,w:first,h:bh});
        if(bw>first)list.push({sx:0,sy:sy,x:x+first,y:y,w:bw-first,h:bh});
    }
    for(var i=0;i<14;i++){
        var height=Math.max(2,Math.round(h*(.003+.092*Math.pow(hsh(i,2),2.3)))),y=Math.round(hsh(i,1)*(h-height));
        var left=hsh(i,3)*.68*w,right=Math.min(w,left+w*(.18+.85*hsh(i,4)));
        if(hsh(i,5)>.55){left=0;right=w}
        var onset=i<3?.13+i*.08:.035+.69*hsh(i,6),span=i<3?.20:.08+.24*hsh(i,7),life=pulse(p,onset,span);
        var dx=(hsh(i,8)>.48?1:-1)*w*(.035+.23*hsh(i,10))*(.7+.3*Math.sin(p*(11+25*hsh(i,9))+i))*life*energy;
        if(life>.03)tear(left,y,right-left,height,dx,h*(hsh(i,11)-.5)*.045*life*energy);
    }
    var split=limit(Math.floor(h*(.23+.54*hsh(400,0)+.20*(p-.5))),0,h-1),slip=pulse(p,.25+.25*hsh(401,0),.19);
    if(slip>.03)tear(0,split,w,h-split,w*(hsh(402,0)>.5?-.085:.12)*slip*energy,0);
    return list;
}
function drawFaultNoise(c,w,h,f,dark,seed){
    seed=seed||0;
    var strength=faultEnergy(f);if(strength<.015)return;
    var p=faultProgress(f),u=Math.max(.6,Math.min(w/1440,h/900)),chars='▓▒░#×+::';c.save();
    for(var i=0;i<40;i++){
        var x=rnd(i+seed,220)*w+Math.sin(p*18+i)*35*u*strength,y=rnd(i+seed,221)*h,len=(8+rnd(i+seed,222)*72)*u;
        c.globalAlpha=strength*(.22+rnd(i+seed,223)*.54);c.fillStyle=i%4===0?'#ed7b2b':dark?'#bdb9b1':'#383633';c.fillRect(x,y,len,(1+rnd(i+seed,224)*3)*u);
        if(i%4===0){c.font=Math.max(9,Math.round(12*u))+'px monospace';c.fillText(chars[i%chars.length]+chars[(i+2)%chars.length],x,y+12*u)}
    }c.restore()
}
function drawFault(c,cx,cy,unit,f,dark,w,h,copy,seed){
    if(f<=.001)return;
    // In the browser preview perform a single contrast reversal; the eye is
    // drawn afterwards so its pigment is not inverted. Native shader does the same.
    var shock=shockPulse(f);if(shock>0){c.save();c.globalAlpha=shock;c.globalCompositeOperation='difference';c.fillStyle='#ffffff';c.fillRect(0,0,w,h);c.restore()}
    drawFaultEye(c,cx,cy,unit,f,dark);
    if(copy){if(copy.width!==w||copy.height!==h){copy.width=w;copy.height=h}var b=copy.getContext('2d');b.clearRect(0,0,w,h);b.drawImage(c.canvas,0,0);var slices=faultSlices(w,h,f,seed);for(var i=0;i<slices.length;i++){var s=slices[i];c.drawImage(copy,s.sx,s.sy,s.w,s.h,s.x,s.y,s.w,s.h)}}
    drawFaultNoise(c,w,h,f,dark,seed)
}
