import QtQuick
import "FaultArt.js" as FaultArt

Item {
    id: eye
    property real intensity: 0
    property real aperture: 0
    property bool drawNormal: false
    property real phase: 0
    property real visualTime: 0
    property real cx: width/2
    property real cy: height/2
    property real unit: 1
    property bool dark: true
    property string colourPhase: dark ? "night" : "day"
    visible: drawNormal || intensity > .001
    onIntensityChanged: ink.requestPaint()
    onApertureChanged: ink.requestPaint()
    onPhaseChanged: ink.requestPaint()
    onVisualTimeChanged: ink.requestPaint()
    onDarkChanged: ink.requestPaint()
    onColourPhaseChanged: ink.requestPaint()
    onDrawNormalChanged: ink.requestPaint()
    onCxChanged: ink.requestPaint()
    onCyChanged: ink.requestPaint()
    onUnitChanged: ink.requestPaint()
    Canvas {
        id: ink; anchors.fill: parent
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
        onPaint: {
            var c=getContext('2d'); c.reset(); c.clearRect(0,0,width,height)
            if(eye.drawNormal) FaultArt.drawEye(c,eye.cx,eye.cy,eye.unit,Math.max(eye.aperture,FaultArt.faultAperture(eye.intensity)),eye.phase,eye.visualTime,eye.dark,eye.intensity>.001,eye.colourPhase)
            else FaultArt.drawFaultEye(c,eye.cx,eye.cy,eye.unit,eye.intensity,eye.dark,eye.colourPhase,eye.phase,eye.visualTime)
        }
    }
}
