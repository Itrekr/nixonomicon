import QtQuick
import "Theme.js" as Theme

// Draw the same ordered wave paths as the desktop. Interpolate positions rather
// than winding the phase backwards at high speed after a long locked interval.
Item {
    id: sea
    property bool dark: true
    property string colourPhase: dark ? "night" : "day"
    property bool paintSky: true
    property var frozenState: ({})
    property real closure: 1
    property real reveal: 0
    property bool authenticated: false
    property real phase: 0
    property double lastTick: 0
    readonly property bool hasState: frozenState && typeof frozenState.phase === 'number'
    readonly property real handoff: hasState ? (1-closure) : 0
    onFrozenStateChanged: { if(hasState){ phase=frozenState.phase;lastTick=Date.now() }; water.requestPaint() }
    onHandoffChanged: water.requestPaint()
    Image {
        anchors.fill: parent
        visible: sea.paintSky
        source: "desktop-art/sky-"+Theme.asset(sea.colourPhase)+".png"
        fillMode: Image.Stretch
        asynchronous: false
    }
    Canvas {
        id: water
        anchors.fill: parent
        renderTarget: Canvas.Image
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
        onPaint: {
            if (width <= 0 || height <= 0) return
            var c=getContext('2d');c.reset();c.clearRect(0,0,width,height)
            c.save();c.scale(width/1440,height/900)
            var base=730,amp=13,ph=sea.phase,z=sea.handoff,s=sea.frozenState
            var layers=[[-44,.62,1.6,'#d0d0ce','#c2c2bf','#343432','#292928'],[2,.85,3.1,'#a5a5a2','#898987','#292928','#20201f'],[47,1,.1,'#5d5d5c','#414142','#20201f','#181817'],[108,1.1,4.2,'#303031','#1c1c1d','#151514','#101010'],[174,.75,2.1,'#19191a','#0b0b0c','#0e0e0e','#080808']]
            var frozenBase=sea.hasState?748-s.mem*110:base, frozenAmp=sea.hasState?9+Math.max(s.cpu,s.memStorm*.72)*30:amp
            var storm=sea.hasState?Math.max(0,Math.min(1,(Math.max(s.cpu,s.memStorm*.85)-.48)/.52)):0
            var previous=[],frozenPrevious=[]
            function ordered(y,b){var k=12,h=Math.max(0,Math.min(1,.5+.5*(y-b)/k));return b+(y-b)*h+k*h*(1-h)}
            for(var i=0;i<layers.length;i++){
                var l=layers[i],current=[],frozenCurrent=[]
                c.beginPath();c.moveTo(-50,910)
                for(var j=0;j<=308;j++){
                    var x=-50+j*5
                    var y=base+l[0]+Math.sin(x*.006+l[2]+ph*.18*(i+1))*amp*l[1]+Math.sin(x*.013-l[2]-ph*.13)*amp*l[1]*.42
                    if(i>0)y=ordered(y,previous[j]+12)
                    current.push(y)
                    var fy=y
                    if(sea.hasState){var fp=s.phase;fy=frozenBase+l[0]+Math.sin(x*.006+l[2]+fp*.18*(i+1))*frozenAmp*l[1]+Math.sin(x*.013-l[2]-fp*.13)*frozenAmp*l[1]*.42+storm*(Math.sin(x*.027+fp*.87+i)*9+Math.sin(x*.052-fp*1.34+i*2)*4)+s.io*18*Math.sin(x*.021)*Math.sin(fp*.55);if(i>0)fy=ordered(fy,frozenPrevious[j]+12)}
                    frozenCurrent.push(fy);c.lineTo(x,y+(fy-y)*z)
                }
                c.lineTo(1490,910);c.closePath()
                var grad=c.createLinearGradient(0,base+l[0]+(frozenBase-base)*z,0,900)
                grad.addColorStop(0,Theme.tone(l[3],l[5],sea.colourPhase));grad.addColorStop(1,Theme.tone(l[4],l[6],sea.colourPhase));c.fillStyle=grad;c.fill()
                previous=current;frozenPrevious=frozenCurrent
            }
            c.restore()
        }
    }
    onDarkChanged: water.requestPaint()
    onColourPhaseChanged: water.requestPaint()
    Timer { interval: 33; repeat: true; running: sea.visible; onTriggered: { var now=Date.now();var dt=sea.lastTick?Math.min(.12,(now-sea.lastTick)/1000):0;sea.lastTick=now;sea.phase+=Math.max(0,dt)*.90;water.requestPaint() } }
}
