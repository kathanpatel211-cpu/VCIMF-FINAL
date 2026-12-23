export default async X=>{const {THREE,W,U,D,v,mix,look,cL,cD,cM,cS,sL,sD,sM,sS,sun,dl,mSun,setSun,HERO,paper,post,reset,scene,C,P,E,lerp,RG,W0,H0}=X;
const pj=(p,c)=>{c.updateMatrixWorld();c.updateProjectionMatrix();const q=p.clone().project(c);return[(q.x+1)/2,(1-q.y)/2]};
const relief=()=>{reset();U.mix_.value=1;U.clay.value=1;W.blocks.visible=true;U.colA.value=U.colB.value=3;U.relMul.value=.35;U.shA.value=.60;U.hBase.value=.10;sL.children[0].visible=false;W.reg.visible=false;sL.background=new THREE.Color(...paper);post.vig=0;post.bloom=.04;post.th=.97;post.grain=0;U.edge.value=1;U.wave.value=2;U.h.value=4.6;U.gap.value=.94};
const S0={
 cover(o={}){reset();const c=cL;c.fov=33;c.near=1;c.far=1500;U.cov.value=1;U.cvd.value.set(.42,.907,-23,15);U.mix_.value=0;W.blocks.visible=true;U.colA.value=U.colB.value=3;U.relMul.value=.35;U.shA.value=.5;U.hBase.value=.06;U.h.value=4.4;U.gap.value=.94;U.wave.value=2;sL.children[0].visible=false;W.reg.visible=true;W.uR.cl.value=0;
  look(c,v(-31,33,-93),v(9,-15,-22));U.eye.value.copy(c.position);U.haze.value=.80;U.hazeD.value=175;U.hazeC.value.set(.74,.83,.89);W.sky.visible=true;W.sky.position.copy(c.position);post.vig=.08;post.bloom=.12;post.grain=.006;post.grade=.6;post.exposure=1.04;
  const L=setSun(sun,v(-5,0,-30),62,130);return[{scene:sL,cam:c,light:{l:sun,pos:L,soft:8}}]},
 results(){relief();const c=cL;c.fov=26;c.near=2;c.far=900;const tg=v(2,0,-3),ry=.36,d=318;look(c,v(tg.x+Math.sin(ry)*d*.62,d*.78,tg.z+Math.cos(ry)*d*.62),tg);U.eye.value.copy(c.position);
  W.rows.length;window.pts=Object.fromEntries(RG.map(r=>[r.n,pj(r.p,c)]));const L=setSun(sun,v(3,0,0),66,130);return[{scene:sL,cam:c,light:{l:sun,pos:L,soft:10}}]},
 south(){relief();const c=cL;c.fov=30;c.near=1;c.far=900;look(c,v(-22,34,86),v(4,-4,2));U.eye.value.copy(c.position);U.haze.value=.9;U.hazeD.value=170;U.hazeC.value.set(...paper);const L=setSun(sun,v(3,0,10),62,130);return[{scene:sL,cam:c,light:{l:sun,pos:L,soft:10}}]},
 ridges(){const g=scene(18.2);U.line.value=0;U.des.value=0;U.dim.value=1;U.mist.value=.22;U.warm.value=.25;U.haze.value=.72;U.hazeC.value.set(.66,.75,.82);post.exposure=.92;post.grade=1;post.scrim=0;post.vig=.1;const c=cL;c.fov=38;look(c,v(14.5,7.4,18),v(20.5,-1.6,-3),0);U.eye.value.copy(c.position);U.hazeD.value=46;W.sky.position.copy(c.position);return g},
 dry(){const g=S0.ridges();U.mix_.value=1;U.mist.value=.12;U.warm.value=.5;U.hazeC.value.set(.80,.76,.69);post.grade=.6;return g},
 stack(){const g=scene(42.3);X.sheets.forEach(q=>{q.material.uniforms.w.value=1.2;q.material.uniforms.k.value=1.25});post.scrim=0;post.vig=.05;const c=cL;c.fov=26;const tg=v(3,24,2),d=385,ry=2.75;look(c,v(tg.x+Math.sin(ry)*d*.92,24+165,tg.z+Math.cos(ry)*d*.92),tg);c.translateX(14);c.updateMatrixWorld();U.eye.value.copy(c.position);window.pts=Object.fromEntries(X.LN.map((l,i)=>[l[1],pj(v(43,8+i*8+.8,-61),c)]));return g},
 lift(){const g=scene(46.6);post.scrim=0;post.fade=0;post.vig=.1;U.hero.value=.8;U.dim.value=.8;U.des.value=.4;post.exposure=1.3;const c=cL;const d=5.2,ry=.35;const tg=HERO.clone().add(v(0,.1,0));look(c,tg.clone().add(v(Math.sin(ry)*d*.8,d*.72,Math.cos(ry)*d*.8)),tg);U.eye.value.copy(c.position);return[{...g[0],focus:c.position.distanceTo(tg)}]},
 block(){const g=scene(47.6);return dio(0)},
 explode(){scene(57);return dio(1)},
 green(){scene(112.0);return dio(2)},
 smc(){scene(106.4);return dio(3)},
 matrix(){const g=scene(72.6);post.vig=0;const c=cM;c.fov=22;look(c,v(-62,128,132),v(1,0,3));U.eye.value.copy(c.position);window.pts={};for(let n=1;n<=5;n++){const a=W.cellPos(n,5),b=W.cellPos(1,n);pts['n'+n]=pj(v(a[0]+6,0,a[1]),c);pts['f'+n]=pj(v(b[0],0,b[1]+6.4),c)}return g},
 globe(){const g=scene(123);post.scrim=0;post.exposure=1;post.fade=0;const c=cS;const h=11500;c.fov=35;c.near=50;c.far=4e4;c.position.set(0,h,900);c.up.set(0,0,-1);c.lookAt(v(0,0,0));c.updateMatrixWorld();W.uG.eye.value.copy(c.position);post.vig=0;return[{scene:sS,cam:c}]},
 season(){const g=scene(24);U.wipe.value=-1;return g}
};return S0;
function dio(k){post.fade=0;post.vig=0;post.bloom=.04;post.grain=0;const c=cD;c.fov=24;const d=k==1?46:36,h=k==1?.40:.52,ry=k==1?-.55:.55,ty=k==1?-.3:-.6;const tg=v(0,ty,0);look(c,v(Math.sin(ry)*Math.cos(h)*d,ty+Math.sin(h)*d,Math.cos(ry)*Math.cos(h)*d),tg);X.fl.position.y=k==1?-4.2:-2.7;
 if(k==1){const a=v(Math.cos(ry)*5+Math.sin(ry)*5,0,-Math.sin(ry)*5+Math.cos(ry)*5);window.pts={surface:pj(v(5,1.4,5),c),soil:pj(v(5,-1,5),c),rock:pj(v(5,-3.2,5),c),surfaceL:pj(v(-5,1.4,5),c),soilL:pj(v(-5,-1,5),c),rockL:pj(v(-5,-3.2,5),c)}}
 return[{scene:sD,cam:c,light:{l:dl,pos:v(-14,17,7),soft:3.4},lens:.10,focus:c.position.distanceTo(tg)-1.5}]}
}
