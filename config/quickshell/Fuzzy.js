.pragma library
// Higher score wins. No match is -1. Prefer exact, prefix, substring, then subsequence.
function score(text, query) {
    text = String(text || '').toLowerCase(); query = String(query || '').toLowerCase();
    if (!query) return 0;
    if (text === query) return 1000;
    if (text.startsWith(query)) return 800 - Math.min(100,text.length-query.length);
    var pos = text.indexOf(query);
    if (pos >= 0) return 600 - Math.min(100,pos);
    var prev = -1, first = -1, points = 0;
    for (var i=0; i<query.length; i++) {
        var j=text.indexOf(query[i],prev+1);
        if(j<0) return -1;
        if(first<0) first=j;
        if(j===prev+1) points+=8;
        if(j===0 || /[\s\-_]/.test(text[j-1])) points+=12;
        prev=j;
    }
    return Math.max(1,300+points-(prev-first)-first);
}
function rank(label, aliases, query) {
    var terms=String(query||'').trim().toLowerCase().split(/\s+/).filter(function(t){return t.length>0;});
    var total=0;
    for(var i=0;i<terms.length;i++) {
        var main=score(label,terms[i]), other=score(aliases,terms[i]);
        if(main<0 && other<0) return -1;
        total+=Math.max(main,other<0?-1:Math.max(1,other-350));
    }
    return total;
}
