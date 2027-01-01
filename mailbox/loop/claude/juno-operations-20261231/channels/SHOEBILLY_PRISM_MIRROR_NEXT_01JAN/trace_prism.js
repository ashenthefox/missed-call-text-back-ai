function tracePrism(theta,beta=3*Math.PI/180,n=1.52,thickness=.10,halfHeight=.55,eyePlaneX=-3,incidentY=0){
  const add=(a,b)=>[a[0]+b[0],a[1]+b[1]],scale=(a,s)=>[a[0]*s,a[1]*s],minus=(a,b)=>add(a,scale(b,-1)),dot=(a,b)=>a[0]*b[0]+a[1]*b[1],u=a=>[Math.cos(a),Math.sin(a)],deg=a=>a*180/Math.PI;
  const frontNormal=u(theta),backNormal=u(theta+beta),frontTangent=u(theta+Math.PI/2),backTangent=u(theta+beta+Math.PI/2),frontOrigin=[0,0],backOrigin=scale(frontNormal,thickness),source=[eyePlaneX,incidentY],inc=[1,0];
  function intersect(p,v,center,N){const q=dot(minus(center,p),N)/dot(v,N);if(q< -1e-10||!Number.isFinite(q))throw Error("Invalid intersection");return add(p,scale(v,Math.max(0,q)));}
  function reflection(d,N){return minus(d,scale(N,2*dot(d,N)));}
  function transmit(d,inward,n1,n2){const cos=dot(d,inward);if(cos<0)throw Error("Wrong normal");const tang=scale(minus(d,scale(inward,cos)),n1/n2),c2=1-dot(tang,tang);if(c2<0)throw Error("Total internal reflection");return add(tang,scale(inward,Math.sqrt(c2)));}
  const f=intersect(source,inc,frontOrigin,frontNormal),weak=reflection(inc,frontNormal),inside=transmit(inc,frontNormal,1,n),b=intersect(f,inside,backOrigin,backNormal),insideBack=reflection(inside,backNormal),exit=intersect(b,insideBack,frontOrigin,frontNormal),strong=transmit(insideBack,scale(frontNormal,-1),n,1);
  const eyeY=(p,d)=>p[1]+(eyePlaneX-p[0])/d[0]*d[1],angle=d=>deg(Math.atan2(-d[1],-d[0]));
  let aperture=[dot(f,frontTangent),dot(minus(b,backOrigin),backTangent),dot(exit,frontTangent)].map(Math.abs);
  return {thetaDeg:deg(theta),frontPoint:f,backPoint:b,exitPoint:exit,weakDirection:weak,strongDirection:strong,weakAngleDeg:angle(weak),strongAngleDeg:angle(strong),weakEyeY:eyeY(f,weak),strongEyeY:eyeY(exit,strong),apertureMax:Math.max(...aperture),aperturePass:Math.max(...aperture)<halfHeight,forwardPaths:weak[0]<0&&strong[0]<0,unitErrors:[inc,weak,inside,insideBack,strong].map(d=>Math.abs(dot(d,d)-1))};
}

// Deterministically solve the parked demonstration's alignment and validate each animated state.
function verifyPrism(){
 let lo=-.2,hi=0;
 if (!(tracePrism(lo).strongEyeY>0 && tracePrism(hi).strongEyeY<0)) throw Error('Day alignment is not bracketed');
 for(let i=0;i<80;i++){let m=(lo+hi)/2;if(tracePrism(m).strongEyeY>0)lo=m;else hi=m;}
 const a=(lo+hi)/2,day=tracePrism(a),night=tracePrism(0);let hits=0,minGap=Infinity,maxNorm=0;
 for(let i=0;i<=400;i++){let t=tracePrism(a*(1-i/400));if(t.aperturePass&&t.forwardPaths)hits++;minGap=Math.min(minGap,Math.abs(t.strongEyeY-t.weakEyeY));maxNorm=Math.max(maxNorm,...t.unitErrors)}
 if(Math.abs(day.strongEyeY)>1e-10||Math.abs(night.weakEyeY)>1e-10||minGap<.4||hits!==401||maxNorm>1e-10)throw Error('Ray validation failed');
 return {day,night,verifiedStates:hits,totalStates:401,minimumEyePlaneBeamGap:minGap,maxNormError:maxNorm,units:'normalized model distance, angles degrees; not specific car geometry'};
}
console.log(JSON.stringify(verifyPrism(),null,2));
