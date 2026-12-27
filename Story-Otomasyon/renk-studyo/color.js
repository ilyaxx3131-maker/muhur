// The same 33³ RGB table drives the preview, MP4 render and .cube export.
const clamp=(x,lo=0,hi=1)=>Math.min(hi,Math.max(lo,x));
const defaults={exposure:0,contrast:0,highlights:0,shadows:0,whites:0,blacks:0,
  temperature:0,tint:0,saturation:100,curve:'linear',mix:100};
function interp(x,points){
  for(let i=1;i<points.length;i++){
    const [u,a]=points[i-1],[v,b]=points[i];
    if(x<=v)return a+(b-a)*clamp((x-u)/(v-u));
  }
  return points.at(-1)[1];
}
function smooth(x){x=clamp(x);return x*x*(3-2*x)}
function tableFor(s,profile){
  const cube=new Uint8Array(33**3*3), channels=[[],[],[]], gain=2**(s.exposure*.5);
  const studio=[[0,2],[9,9],[24,25],[52,57],[98,108],[145,154],[185,184],[217,205],[240,219],[255,229]];
  const temp=s.temperature*.0016, tint=s.tint*.0013;
  const offsets=[temp+tint*.38,-tint,-temp+tint*.38];
  for(let c=0;c<3;c++)for(let i=0;i<33;i++){
    let x=i/32;
    let v=gain*(x+offsets[c]*4*x*(1-x));
    v+=s.contrast*.0035*(v-.45);
    const y=clamp(v);
    v+=s.shadows*.0025*(1-smooth((y-.18)/.47))*smooth(y/.18)
      +s.highlights*.0022*smooth((y-.4)/.4)*(1-smooth((y-.8)/.25))
      +s.blacks*.0015*(1-smooth(y/.42))+s.whites*.0018*smooth((y-.6)/.4);
    if(s.curve==='ariya')v=interp(v,profile.rgb_master_curve.samples);
    if(s.curve==='story'){
      const a=v*255;
      v=(interp(a,studio)+(c===2?interp(a,[[0,0],[60,2],[182,4],[255,0]]):c===1?interp(a,[[0,0],[145,1],[255,0]]):0))/255;
    }
    channels[c].push(v);
  }
  let k=0;
  for(let b=0;b<=32;b++)for(let g=0;g<=32;g++)for(let r=0;r<=32;r++){
    const R=channels[0][r],G=channels[1][g],B=channels[2][b],l=.2126*R+.7152*G+.0722*B;
    const color=(x,z)=>Math.round(255*clamp(z/32+(clamp(l+(x-l)*s.saturation/100)-z/32)*s.mix/100));
    cube[k++]=color(R,r);cube[k++]=color(G,g);cube[k++]=color(B,b);
  }
  return cube;
}
const indices=Array.from({length:256},(_,i)=>Math.min(31,i*32/255|0)),frac=indices.map((ix,i)=>i*32/255-ix);
function paintPixels(image,lut,split=0){
  const p=image.data, left=Math.floor(image.width*split)*4, step=image.width*4;
  for(let y=0;y<p.length;y+=step)for(let k=y+left;k<y+step;k+=4){
    const r=p[k],g=p[k+1],b=p[k+2],x=frac[r],v=frac[g],z=frac[b];
    let a=3*indices[r]+99*indices[g]+3267*indices[b];
    for(let i=0;i<3;i++,a++){
      const m=(lut[a]*(1-x)+lut[a+3]*x)*(1-v)+(lut[a+99]*(1-x)+lut[a+102]*x)*v;
      const n=(lut[a+3267]*(1-x)+lut[a+3270]*x)*(1-v)+(lut[a+3366]*(1-x)+lut[a+3369]*x)*v;
      p[k+i]=m*(1-z)+n*z;
    }
  }
  return image;
}
function renderer(canvas){
  const gl=canvas.getContext('webgl2',{alpha:false,preserveDrawingBuffer:true,antialias:false});
  if(!gl){
    const ctx=canvas.getContext('2d',{willReadFrequently:true});
    return (src,lut,split)=>{
      const w=canvas.width,h=canvas.height;
      ctx.drawImage(src,0,0,w,h);
      ctx.putImageData(paintPixels(ctx.getImageData(0,0,w,h),lut,split),0,0);
    };
  }
  const program=gl.createProgram();
  function shader(kind,source){
    const s=gl.createShader(kind);gl.shaderSource(s,source);gl.compileShader(s);
    if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));
    gl.attachShader(program,s);
  }
  shader(gl.VERTEX_SHADER,`#version 300 es
  out vec2 uv;
  void main(){
    vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    uv=vec2(p.x,1.-p.y);gl_Position=vec4(p*2.-1.,0.,1.);
  }`);
  shader(gl.FRAGMENT_SHADER,`#version 300 es
  precision highp float;
  in vec2 uv; out vec4 pixel;
  uniform sampler2D frame;
  uniform highp sampler3D colors;
  uniform float divider;
  void main(){
    vec3 rgb=texture(frame,uv).rgb;
    pixel=vec4(uv.x<divider?rgb:texture(colors,(rgb*32.+.5)/33.).rgb,1.);
  }`);
  gl.linkProgram(program);gl.useProgram(program);
  gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);
  function texture(unit,type,name){
    gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(type,gl.createTexture());
    gl.texParameteri(type,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
    gl.texParameteri(type,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    for(const a of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(type,a,gl.CLAMP_TO_EDGE);
    gl.uniform1i(gl.getUniformLocation(program,name),unit);
  }
  texture(0,gl.TEXTURE_2D,'frame');texture(1,gl.TEXTURE_3D,'colors');
  const divider=gl.getUniformLocation(program,'divider');
  let last;
  return (src,lut,split)=>{
    gl.viewport(0,0,canvas.width,canvas.height);
    if(last!==lut){
      gl.activeTexture(gl.TEXTURE1);
      gl.texImage3D(gl.TEXTURE_3D,0,gl.RGB8,33,33,33,0,gl.RGB,gl.UNSIGNED_BYTE,lut);
      last=lut;
    }
    gl.activeTexture(gl.TEXTURE0);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,src);
    gl.uniform1f(divider,split);gl.drawArrays(gl.TRIANGLES,0,3);
  };
}
