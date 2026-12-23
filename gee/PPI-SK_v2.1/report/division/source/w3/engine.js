import * as THREE from './three.module.js';
export { THREE };
const _p=new URLSearchParams(location.search);export const W=+(_p.get('w')||1240),H=+(_p.get('h')||1754),EX=2.6;
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), lerp=(a,b,t)=>a+(b-a)*t;
export const E={io:t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2, o:t=>1-Math.pow(1-t,4), x:t=>t>=1?1:1-Math.pow(2,-10*t), i:t=>t*t*t, s:t=>t*t*(3-2*t), l:t=>t, soft:t=>.5-.5*Math.cos(Math.PI*t)};
export const P=(t,a,b,e=E.io)=>e(clamp((t-a)/(b-a)));
export const el=document.getElementById('gl');
export const R=new THREE.WebGLRenderer({canvas:el,antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
export const Q=+(new URLSearchParams(location.search).get('q')||1);
R.setPixelRatio(1);R.setSize(W*Q,H*Q,false);R.outputColorSpace=THREE.LinearSRGBColorSpace;R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;R.autoClear=true;
THREE.ColorManagement.enabled=false;
const TL=new THREE.TextureLoader();
export const tex=(u,o={})=>TL.loadAsync(u).then(t=>{t.colorSpace=THREE.NoColorSpace;t.anisotropy=o.an??4;if(o.wrap)t.wrapS=t.wrapT=THREE.RepeatWrapping;if(o.nomip){t.generateMipmaps=false;t.minFilter=THREE.LinearFilter}return t});
export const buf=(u,T)=>fetch(u).then(r=>r.arrayBuffer()).then(b=>new T(b));
/* ---------- accumulation pipeline: AA + motion blur + lens + soft light from one loop ---------- */
const rt=new THREE.WebGLRenderTarget(W*Q,H*Q,{type:THREE.HalfFloatType,depthBuffer:true}), acc=new THREE.WebGLRenderTarget(W*Q,H*Q,{type:THREE.HalfFloatType,depthBuffer:false});
const bl=[0,1].map(()=>new THREE.WebGLRenderTarget(480,Math.round(480*H/W),{type:THREE.HalfFloatType,depthBuffer:false}));
const qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1),qg=new THREE.PlaneGeometry(2,2);
const vs='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const mk=(fs,u,o={})=>{const m=new THREE.ShaderMaterial({vertexShader:vs,fragmentShader:fs,uniforms:u,depthTest:false,depthWrite:false,...o});const s=new THREE.Scene();s.add(new THREE.Mesh(qg,m));return{m,s}};
const add=mk('uniform sampler2D a;uniform float k;varying vec2 v;void main(){gl_FragColor=vec4(min(texture2D(a,v).rgb,4.)*k,1.);}',{a:{value:rt.texture},k:{value:1}},{blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor});
const blur=mk('uniform sampler2D a;uniform vec2 d;uniform float th;varying vec2 v;void main(){vec3 c=vec3(0.);float w=0.;for(int i=-8;i<=8;i++){float g=exp(-float(i*i)/26.);c+=max(texture2D(a,v+d*float(i)).rgb-th,0.)*g;w+=g;}gl_FragColor=vec4(c/w,1.);}',{a:{value:null},d:{value:new THREE.Vector2()},th:{value:0}});
export const post={exposure:1,vig:.28,bloom:.35,th:.72,fade:0,fadeCol:[0,0,0],grain:.018,scrim:0,scrimCol:[0,0,0],sun:[0,0,0],grade:0};
const fin=mk(`uniform sampler2D a,b;uniform float ex,vig,bloom,fade,gr,sd,scrim;uniform vec3 fc,sc,sn;uniform float gd;varying vec2 v;
vec3 glare(){vec2 A=vec2(1.7778,1.),d=(v-sn.xy)*A;float r=length(d),an=atan(d.y,d.x);vec3 o=vec3(1.,.93,.80)*exp(-r*r*2600.)*5.;o+=vec3(1.,.66,.34)*.030/(r*r*26.+.030)*.95;o+=vec3(1.,.42,.16)*exp(-r*2.7)*.34;
 float ry=pow(abs(cos(an*4.+.35)),90.)+.6*pow(abs(cos(an*7.+1.2)),160.);o+=vec3(1.,.80,.56)*ry*exp(-r*6.5)*.55;o+=vec3(.42,.66,1.)*exp(-abs(d.y)*150.)*exp(-abs(d.x)*1.35)*.42;o+=vec3(1.,.8,.6)*exp(-abs(d.y)*420.)*exp(-abs(d.x)*2.6)*.8;
 for(int i=0;i<4;i++){float k=.55+.42*float(i);vec2 g=mix(sn.xy,vec2(1.)-sn.xy,k);float q=length((v-g)*A),R=.022+.020*float(i);o+=mix(vec3(.25,.55,.9),vec3(.9,.45,.2),float(i)/3.)*smoothstep(R,R*.82,q)*(.35+.65*smoothstep(R*.4,R,q))*.035;}return o*sn.z;}
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+sd)*43758.5453);}
void main(){vec3 c=texture2D(a,v).rgb*ex;c+=texture2D(b,v).rgb*bloom;if(sn.z>0.)c+=glare();vec2 q=(v-.5)*vec2(1.25,1.);c*=1.-vig*smoothstep(.25,.95,length(q)*1.25);
c=c/(1.+max(vec3(0.),c-1.)*.6);if(gd>0.){vec3 s=clamp(c,0.,1.);c=mix(c,s*s*(3.-2.*s),.42*gd);float L=dot(c,vec3(.3,.59,.11));c=mix(vec3(L),c,1.+.10*gd);c+=gd*mix(vec3(-.010,.004,.020),vec3(.034,.010,-.034),smoothstep(.08,.75,L))*smoothstep(0.,.06,L);c=max(c,0.);}c=mix(c,sc,scrim*smoothstep(.62,.0,v.x)*.9);c=mix(c,fc,fade);c+=(h(gl_FragCoord.xy)-.5)*gr;gl_FragColor=vec4(c,1.);}`,
{a:{value:acc.texture},b:{value:bl[1].texture},ex:{value:1},vig:{value:.3},bloom:{value:.3},fade:{value:0},gd:{value:0},sn:{value:new THREE.Vector3()},gr:{value:.02},sd:{value:0},scrim:{value:0},fc:{value:new THREE.Vector3()},sc:{value:new THREE.Vector3()}});
const hal=(i,b)=>{let f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i=Math.floor(i/b)}return r};
/* draw(ts, k) must set the world for sub-time ts and return {scene,cam,lens,focus,light} (or a list with alphas) */
export function frame(t,fps,N,draw){
  R.setRenderTarget(acc);R.setClearColor(0,1);R.clear();
  for(let i=0;i<N;i++){
    const ts=t+(i/N-.5)*.55/fps, jx=hal(i+1,2)-.5, jy=hal(i+1,3)-.5;
    for(const d of draw(ts,i,N)){
      const {scene,cam,lens=0,focus=1,light,a=1,bg=0}=d; if(a<=0)continue;
      cam.updateMatrixWorld();const p0=cam.position.clone(),q0=cam.quaternion.clone();
      cam.setViewOffset(W,H,jx,jy,W,H);
      if(lens){const r=lens*Math.sqrt((i+.5)/N),th=i*2.39996;const x=new THREE.Vector3(1,0,0).applyQuaternion(q0),y=new THREE.Vector3(0,1,0).applyQuaternion(q0),f=new THREE.Vector3(0,0,-1).applyQuaternion(q0).multiplyScalar(focus).add(p0);cam.position.addScaledVector(x,r*Math.cos(th)).addScaledVector(y,r*Math.sin(th));const up=cam.up.clone();cam.up.copy(y);cam.lookAt(f);cam.up.copy(up)}
      cam.updateProjectionMatrix();
      if(light){const L=light.l,b=light.pos,s=light.soft||0;L.position.set(b.x+(hal(i+1,5)-.5)*s,b.y+(hal(i+1,7)-.5)*s,b.z+(hal(i+1,2)-.5)*s)}
      R.setRenderTarget(rt);R.setClearColor(bg,1);R.clear();R.autoClear=false;const al=scene.background;R.render(scene,cam);if(d.over)for(const o of d.over){R.clearDepth();if(o.cam!==cam){o.cam.setViewOffset(W,H,jx,jy,W,H);o.cam.updateProjectionMatrix()}R.render(o.scene,o.cam);o.cam.clearViewOffset()}
      cam.position.copy(p0);cam.quaternion.copy(q0);cam.clearViewOffset();
      add.m.uniforms.k.value=a/N;R.autoClear=false;R.setRenderTarget(acc);R.render(add.s,qc);R.autoClear=true;
    }
  }
  const px=1/480,py=W/H/480;
  blur.m.uniforms.a.value=acc.texture;blur.m.uniforms.d.value.set(px*1.3,0);blur.m.uniforms.th.value=post.th;R.setRenderTarget(bl[0]);R.render(blur.s,qc);
  blur.m.uniforms.a.value=bl[0].texture;blur.m.uniforms.d.value.set(0,py*1.3);blur.m.uniforms.th.value=0;R.setRenderTarget(bl[1]);R.render(blur.s,qc);
  const u=fin.m.uniforms;u.ex.value=post.exposure;u.vig.value=post.vig;u.bloom.value=post.bloom;u.fade.value=post.fade;u.gr.value=post.grain;u.sd.value=(t*61.7)%50;u.scrim.value=post.scrim;u.gd.value=post.grade;u.sn.value.set(...post.sun);u.fc.value.set(...post.fadeCol);u.sc.value.set(...post.scrimCol);
  R.setRenderTarget(null);R.render(fin.s,qc);
}
