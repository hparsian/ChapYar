importScripts('./ort.wasm.min.js');
ort.env.wasm.numThreads=1;
ort.env.wasm.wasmPaths=new URL('./',self.location.href).href;
const sessions={};
onmessage=async({data:{kind,pixels}})=>{
 try{
  const orientation=kind==='ori',size=orientation?224:256,n=size*size;
  const buf=new Float32Array(3*n);
  for(let k=0;k<3;k++){
   const mean=orientation?[.485,.456,.406][k]:0,sd=orientation?[.229,.224,.225][k]:1;
   for(let i=0;i<n;i++)buf[i+k*n]=(pixels[i*4+k]/255-mean)/sd
  }
  const session=sessions[kind]??=await ort.InferenceSession.create('./'+kind+'.onnx',{executionProviders:['wasm']});
  const out=(await session.run({[session.inputNames[0]]:new ort.Tensor('float32',buf,[1,3,size,size])}))[session.outputNames[0]];
  if(orientation)return postMessage({scores:Array.from(out.data)});
  const {decodeHeatmap}=await import('./worker/postprocess.js');
  const {corners,confidences}=decodeHeatmap(out.data,out.dims,1,1,.3);
  postMessage({quad:corners?.map(p=>[p.x,p.y]),confidences})
 }catch(e){postMessage({error:String(e)})}
};
