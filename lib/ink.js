/* 水墨着色器：把灰度场景变成真的墨——洇、积墨边、浓淡、飞白、宣纸 */
window.Ink = (w, h) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const G = c.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false }), sh = (t, s) => { const o = G.createShader(t); G.shaderSource(o, s); G.compileShader(o); if (!G.getShaderParameter(o, G.COMPILE_STATUS)) throw new Error(G.getShaderInfoLog(o)); return o; };
  const p = G.createProgram(); G.attachShader(p, sh(G.VERTEX_SHADER, `#version 300 es
in vec2 a; out vec2 v; void main(){ v = a*.5+.5; v.y = 1.-v.y; gl_Position = vec4(a,0,1); }`)); G.attachShader(p, sh(G.FRAGMENT_SHADER, `#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform sampler2D S, C; uniform float boil, inv, wet, dry;
float h(vec2 p){ p = fract(p*vec2(123.34,345.45)); p += dot(p,p+34.345); return fract(p.x*p.y); }
float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y); }
float fb(vec2 p){ float s=0.,a=.5; for(int i=0;i<4;i++){ s+=a*n(p); p=p*2.03+7.1; a*=.5; } return s; }
void main(){ vec2 q = v*vec2(1.,1.7778); vec2 w1 = vec2(fb(q*170.+boil), fb(q*170.+40.+boil))-.47, w2 = vec2(fb(q*34.+3.), fb(q*34.+60.))-.47;
  vec2 u = v + w1*.0042 + w2*.0052;
  float d0 = 1.-texture(S,u).r, d1 = 1.-textureLod(S,u,2.6).r, d2 = 1.-textureLod(S,v+w2*.02,4.4).r, d3 = 1.-textureLod(S,v,6.).r;
  float tone = fb(q*vec2(4.,3.)+11.), tone2 = fb(q*vec2(19.,15.)+2.), gr = n(q*760.), dm = 0.; vec2 qr = mat2(.87,-.5,.5,.87)*q; qr += (fb(q*5.)-.5)*.05; float fib = fb(vec2(qr.x*22., qr.y*190.));
  float edge = clamp((d0-d1)*1.7,0.,1.), core = d0*(.66+.38*tone+.2*(tone2-.4)) + edge*.42;
  float fringe = smoothstep(.16,.8,d2+(fb(q*95.)-.5)*.75)*(1.-d0)*.34*wet;
  float streak = smoothstep(.5,.78,fib)*smoothstep(.35,.62,tone2)*dry*smoothstep(.05,.5,d0)*(1.-smoothstep(.75,1.,d1));
  float D = max(core-streak,0.) + fringe + d3*.12*wet; D *= .88+.2*gr; D += (fb(q*2.3+30.)-.45)*.05;
  float pf = fb(vec2(q.x*70.,q.y*420.))*.5+fb(vec2(q.x*420.,q.y*70.))*.5; vec3 pa = vec3(.945,.918,.855)*(.955+.075*pf)*(.985+.03*n(q*900.)); float vg = smoothstep(.95,.35,length((v-.5)*vec2(.95,1.)));
  vec3 col = pa*mix(.86,1.,vg)*exp(-max(D,0.)*vec3(3.05,2.95,2.7)); vec3 dk = vec3(.045,.047,.055)*(.8+.5*pf)+pa*pow(clamp(D*1.02,0.,1.),1.25)*vec3(.98,.97,.94); col = mix(col,dk,inv);
  vec4 k = texture(C,v+w1*.0025+w2*.0016); if(k.a>.003){ vec3 kc=k.rgb/k.a; float g2=.93+.13*tone2-.05*gr; col = mix(col, kc*g2*mix(vec3(1.),pa*1.06,.55), k.a); } o = vec4(col,1.); }`)); G.linkProgram(p); if (!G.getProgramParameter(p, G.LINK_STATUS)) throw new Error(G.getProgramInfoLog(p)); G.useProgram(p);
  const b = G.createBuffer(); G.bindBuffer(G.ARRAY_BUFFER, b); G.bufferData(G.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), G.STATIC_DRAW); const a = G.getAttribLocation(p, 'a'); G.enableVertexAttribArray(a); G.vertexAttribPointer(a, 2, G.FLOAT, false, 0, 0); const U = (n) => G.getUniformLocation(p, n), tx = [0, 1].map((i) => { const t = G.createTexture(); G.activeTexture(G.TEXTURE0 + i); G.bindTexture(G.TEXTURE_2D, t); for (const [k, x] of [[G.TEXTURE_WRAP_S, G.CLAMP_TO_EDGE], [G.TEXTURE_WRAP_T, G.CLAMP_TO_EDGE], [G.TEXTURE_MIN_FILTER, i ? G.LINEAR : G.LINEAR_MIPMAP_LINEAR], [G.TEXTURE_MAG_FILTER, G.LINEAR]]) G.texParameteri(G.TEXTURE_2D, k, x); return t; }); G.uniform1i(U('S'), 0); G.uniform1i(U('C'), 1);
  return (s, k, { boil = 0, inv = 0, wet = 1, dry = .5 } = {}) => { [s, k].forEach((e, i) => { G.activeTexture(G.TEXTURE0 + i); G.bindTexture(G.TEXTURE_2D, tx[i]); G.pixelStorei(G.UNPACK_PREMULTIPLY_ALPHA_WEBGL, i === 1); G.texImage2D(G.TEXTURE_2D, 0, G.RGBA, G.RGBA, G.UNSIGNED_BYTE, e); if (!i) G.generateMipmap(G.TEXTURE_2D); }); for (const [q, x] of Object.entries({ boil, inv, wet, dry })) G.uniform1f(U(q), x); G.viewport(0, 0, w, h); G.drawArrays(G.TRIANGLES, 0, 3); return c; };
};
