import React from 'react';
import {AbsoluteFill, Freeze, Img, OffthreadVideo, Series, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/google-fonts/Inter';
import {renk, yaziTipi} from '../marka';
import takip from '../../public/guncelleme/takip.json';
import zamanlama from '../../public/guncelleme/zamanlama.json';
const terminal = '$ parallax.py c1-kafe.png --hareket push --codec prores\nModel: Depth-Anything-V2-Small · aygıt: mps\nDerinlik süresi: 2.3 sn\nKare 120/120\nToplam süre: 94.2 sn\n$ takip.py kulaklik-orbit.mov --nokta 0,1470,2050\nAygıt: mps; kare: 270; analiz: 256x256\nBitti: 56.2 sn\n';

export const sureler = [101, 99, 191, 259, 195, 149, 165, 125] as const;
export const toplamSure = 1284;
const W = 2160, H = 3840, R = 'guncelleme/';
const inter = loadFont('normal', {weights: ['600'], subsets: ['latin', 'latin-ext']}).fontFamily;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const lerp = (f:number, a:number,b:number,x:number,y:number) => interpolate(f,[a,b],[x,y],clamp);
// Alt kenarda derinlik dikişi olan klipler: üstten sabitleyip %11 büyüt, alt bant kadraj dışına çıksın.
const KENAR = new Set(['kafe-push.mov','kafe-fincan-alfa.mov','kapadokya-push.mov','kapadokya-push-dvideo.mov','sokak-titrek.mov','sokak-sabit.mov']);
const kenarStil = (name:string):React.CSSProperties => KENAR.has(name)?{transform:'scale(1.11)',transformOrigin:'50% 0%'}:{};
const video = (name:string, style:React.CSSProperties = {}, startFrom=0) => <OffthreadVideo src={staticFile(R+name)} muted startFrom={startFrom} style={{width:'100%',height:'100%',objectFit:'cover',...kenarStil(name),...style}} />;
const pic = (name:string, style:React.CSSProperties = {}) => <Img src={staticFile(R+name)} style={{width:'100%',height:'100%',objectFit:'cover',...style}} />;
const shade = <AbsoluteFill style={{background:'linear-gradient(180deg,#09090B90,transparent 35%,transparent 62%,#09090B70)',pointerEvents:'none'}}/>;
const textShadow = '0 8px 30px #09090BDD, 0 2px 8px #09090B';
const Badge:React.FC<{n:string;label:string;top:number}> = ({n,label,top}) => <div style={{position:'absolute',top,left:110,display:'flex',alignItems:'center',gap:20,padding:'15px 28px 15px 15px',borderRadius:100,background:'#09090BBC',color:renk.beyaz,fontFamily:inter,fontSize:72,fontWeight:600,whiteSpace:'nowrap',zIndex:20}}><div style={{width:110,height:110,borderRadius:'50%',background:renk.kirmizi,display:'grid',placeItems:'center',fontFamily:yaziTipi,fontWeight:800}}>{n}</div>{label}</div>;
const Label:React.FC<{children:React.ReactNode;top:number;left?:number;right?:number}> = ({children,top,left,right}) => <div style={{position:'absolute',top,left,right,padding:'16px 28px',borderRadius:50,background:'#FFFFFFEB',color:renk.siyah,fontFamily:inter,fontSize:60,fontWeight:600,whiteSpace:'nowrap',zIndex:20}}>{children}</div>;
const ModelEtiketi:React.FC<{children:React.ReactNode;top:number;left?:number;right?:number}> = ({children,top,left,right}) => {const f=useCurrentFrame();return <div style={{position:'absolute',top,left,right,display:'flex',alignItems:'center',gap:20,padding:'14px 25px',borderLeft:`2px solid ${renk.kirmizi}`,borderRadius:18,background:'rgba(9,9,11,0.6)',fontFamily:inter,fontSize:56,fontWeight:600,color:'rgba(255,255,255,0.9)',whiteSpace:'nowrap',zIndex:21,opacity:lerp(f,10,22,0,1),transform:`translateY(${lerp(f,10,22,20,0)}px)`}}><span style={{fontSize:44,letterSpacing:5,color:renk.kirmizi}}>MODEL</span>{children}</div>};

export const GuncS1:React.FC = () => <AbsoluteFill style={{background:renk.siyah}}>
  <Freeze frame={0}>{video('kafe-push.mov')}</Freeze>
  <Sequence from={18}>{video('kafe-push.mov')}</Sequence>
  <AbsoluteFill style={{background:'linear-gradient(180deg,transparent 32%,#09090B55 45%,transparent 65%)'}}/>
  <div style={{position:'absolute',top:1830,left:80,right:80,textAlign:'center',fontFamily:yaziTipi,fontWeight:800,fontSize:220,lineHeight:1.13,color:renk.beyaz,textShadow,zIndex:2}}><div>BU FOTOĞRAF</div><div><span style={{color:renk.kirmizi}}>HAREKET</span> ETMİYORDU</div></div>
  <Freeze frame={0}><OffthreadVideo src={staticFile(R+'kafe-fincan-alfa.mov')} muted transparent style={{width:'100%',height:'100%',objectFit:'cover',zIndex:3,...kenarStil('kafe-fincan-alfa.mov')}}/></Freeze>
  <Sequence from={18}><OffthreadVideo src={staticFile(R+'kafe-fincan-alfa.mov')} muted transparent style={{width:'100%',height:'100%',objectFit:'cover',zIndex:3,...kenarStil('kafe-fincan-alfa.mov')}}/></Sequence>
  <ModelEtiketi top={3260} right={90}>Depth Anything V2 · BiRefNet</ModelEtiketi>
</AbsoluteFill>;

const terminalLines=terminal.trimEnd().split('\n');
const Panel:React.FC<{f:number}> = ({f}) => {const chars=Math.floor(lerp(f,0,23,0,terminal.length));let left=chars;return <div style={{position:'absolute',left:100,right:100,top:1260,height:1420,background:renk.antrasit,border:'3px solid #FFFFFF33',borderRadius:34,boxShadow:'0 50px 140px #000B',overflow:'hidden'}}><div style={{height:100,background:'#17171A',display:'flex',alignItems:'center',gap:16,paddingLeft:36}}>{[0,1,2].map(i=><div key={i} style={{width:20,height:20,borderRadius:20,background:i===0?renk.kirmizi:'#777'}}/>)}</div><div style={{padding:55,font:'52px/1.5 Menlo, monospace',color:'#E9E9EC',whiteSpace:'pre-wrap'}}>{terminalLines.map((line,i)=>{const s=line.slice(0,Math.max(0,left));left-=line.length+1;return <div key={i}><span style={{color:renk.kirmizi}}>{s.startsWith('$')?'$ ':''}</span>{s.startsWith('$')?s.slice(2):s}</div>})}</div></div>};
export const GuncS2:React.FC = () => {const f=useCurrentFrame();const shot=Math.min(3,Math.floor(f/25));const local=f-shot*25;const whip=shot>0 && local<8;const shift=whip?lerp(local,0,8,shot%2?440:-440,0):0;const shotView=[<div style={{position:'absolute',left:120,right:120,top:1220,height:1420,background:'#19191B',padding:28,borderRadius:30,boxShadow:'0 45px 120px #000C'}}>{pic('s2-filmcraft.png',{objectFit:'contain',transform:`scale(${1+local*.002})`})}</div>,<Panel f={local}/>,pic('kapadokya-push-derinlik.png',{transform:`scale(${1+local*.003})`}),video('takip-onizleme.mp4')][shot];return <AbsoluteFill style={{background:renk.siyah,overflow:'hidden'}}>
 <div style={{position:'absolute',inset:0,transform:`translateX(${shift}px)`,filter:whip?'blur(18px)':'none'}}>{shotView}</div>
 <AbsoluteFill style={{background:'linear-gradient(180deg,#09090BEE 4%,#09090BCD 28%,transparent 48%)'}}/>
 <div style={{position:'absolute',top:590,left:85,right:85,fontFamily:yaziTipi,fontWeight:800,fontSize:220,lineHeight:1.12,textAlign:'center',color:renk.beyaz,background:'radial-gradient(ellipse at center,#09090BCC 0%,#09090B77 48%,transparent 75%)',textShadow,transform:`translateY(${lerp(f,0,8,90,0)}px)`,opacity:lerp(f,0,8,0,1)}}>SİSTEM<br/><span style={{color:renk.kirmizi}}>GÜNCELLEMESİ</span></div>
 </AbsoluteFill>};

export const GuncS3:React.FC = () => {const f=useCurrentFrame();const depth=lerp(f,15,30,1,0),orbit=lerp(f,88,98,0,1);return <AbsoluteFill style={{background:renk.siyah}}>
 <div style={{position:'absolute',top:0,width:W,height:1920,overflow:'hidden'}}>{pic('kapadokya-duz.png')}</div>
 <div style={{position:'absolute',top:1920,width:W,height:1920,overflow:'hidden'}}>
  <AbsoluteFill>{video('kapadokya-push.mov')}</AbsoluteFill>
  <AbsoluteFill style={{opacity:depth}}>{video('kapadokya-push-dvideo.mov')}</AbsoluteFill>
  <AbsoluteFill style={{opacity:orbit}}>{video('kapadokya-orbit.mov')}</AbsoluteFill>
 </div>
 <div style={{position:'absolute',top:1917,left:0,right:0,height:6,background:renk.kirmizi}}/>
 <Label top={300} left={85}>ÖNCE · DÜZ FOTOĞRAF</Label><Label top={2190} left={85}>SONRA · DERİNLİK</Label>
 <Badge n="1" label="Tek kareden sinematik hareket" top={1850}/>
 <ModelEtiketi top={2060} left={110}>Depth Anything V2</ModelEtiketi>
 </AbsoluteFill>};

const track=takip as {nokta:number;kare:number;x:number;y:number;gorunur:boolean}[];
const points=[0,1].map(n=>track.filter(p=>p.nokta===n));
const point=(n:number,f:number)=>{const a=points[n].slice(Math.max(0,f-1),Math.min(270,f+2)).filter(x=>x.gorunur);if(!a.length)return null;return {x:a.reduce((s,x)=>s+x.x,0)/a.length,y:a.reduce((s,x)=>s+x.y,0)/a.length};};
export const GuncS4:React.FC = () => {const f=useCurrentFrame();const p0=point(0,f),p1=point(1,f),z=lerp(f,0,258,1,1.12),pulse=lerp(f,0,9,0,1);return <AbsoluteFill style={{background:renk.siyah,overflow:'hidden'}}>
 <AbsoluteFill style={{transform:`scale(${z})`}}>{video('kulaklik-orbit.mov')}{[p0,p1].map((p,i)=>p&&<React.Fragment key={i}><div style={{position:'absolute',left:p.x-14,top:p.y-14,width:28,height:28,borderRadius:'50%',background:renk.kirmizi,boxShadow:`0 0 24px ${renk.kirmizi}`,zIndex:5}}/><div style={{position:'absolute',left:p.x-48-pulse*28,top:p.y-48-pulse*28,width:96+pulse*56,height:96+pulse*56,border:`5px solid ${renk.kirmizi}`,borderRadius:'50%',opacity:1-pulse*.7}}/></React.Fragment>)}
 {p0&&f>=9&&<svg style={{position:'absolute',left:p0.x-55,top:p0.y-115}} width="150" height="150" viewBox="0 0 150 150"><path d="M15 75h105m-35-35 35 35-35 35" fill="none" stroke={renk.kirmizi} strokeWidth="14" strokeLinecap="round" strokeLinejoin="round"/></svg>}
 {p1&&f>=9&&<><svg style={{position:'absolute',left:p1.x-360,top:p1.y-220}} width="360" height="230"><path d="M360 220L100 15H10" fill="none" stroke="white" strokeWidth="6"/></svg><div style={{position:'absolute',right:2160-(p1.x-255),top:p1.y-255,padding:'25px 45px',borderRadius:90,background:'white',fontFamily:yaziTipi,fontSize:86,fontWeight:800,whiteSpace:'nowrap',color:renk.siyah}}>YENİ · <span style={{color:renk.kirmizi}}>₺2.499</span></div></>}
 </AbsoluteFill>{shade}<Badge n="2" label="Yazı ürünle hareket eder" top={380}/>
 <ModelEtiketi top={540} left={110}>TAPIR · Google DeepMind</ModelEtiketi>
 </AbsoluteFill>};
export const GuncS5:React.FC = () => {const f=useCurrentFrame();const edge=lerp(f,45,57,0,W);return <AbsoluteFill style={{background:renk.siyah}}>
 {video('sokak-titrek.mov')}
 {f>=45&&<div style={{position:'absolute',inset:0,clipPath:`inset(0 ${W-edge}px 0 0)`}}>{video('sokak-sabit.mov')}</div>}
 {f>=45&&f<57&&<div style={{position:'absolute',left:edge-4,top:0,bottom:0,width:8,background:renk.kirmizi}}/>}
 {shade}<Badge n="3" label="El çekimi → gimbal gibi" top={380}/>
 <Label top={600} left={90}>{f<51?'ÖNCE':'SONRA'}</Label>
 <ModelEtiketi top={540} right={90}>OpenCV optik akış</ModelEtiketi>
 <div style={{position:'absolute',top:315,right:80,color:'#FFFFFFC9',fontFamily:inter,fontSize:48,fontWeight:600,textShadow}}>DEMO · YAPAY SARSINTI</div>
 </AbsoluteFill>};

const cards=[['rotate-3d.svg','3D mekân turu'],['camera.svg','Stüdyosuz ürün fotoğrafı'],['audio-lines.svg','Markana özel müzik']];
export const GuncS6:React.FC = () => {const f=useCurrentFrame();return <AbsoluteFill style={{background:`radial-gradient(circle at ${50+Math.sin(f/35)*8}% 55%,${renk.kirmizi}26,transparent 42%),linear-gradient(145deg,${renk.siyah},${renk.antrasit})`}}>
 <div style={{position:'absolute',top:620,left:120,color:renk.kirmizi,fontFamily:inter,fontWeight:600,fontSize:110,letterSpacing:24}}>YAKINDA</div>
 {cards.map(([icon,title],i)=>{const start=i*50,age=f-start;if(age<0)return null;const enter=lerp(age,0,12,0,1);const active=Math.min(2,Math.floor(f/50))===i;const y=1300+i*440;return <div key={i} style={{position:'absolute',left:160,width:1840,top:y,height:360,boxSizing:'border-box',display:'flex',alignItems:'center',gap:55,padding:'35px 55px',borderRadius:34,border:`3px solid ${active?renk.kirmizi:'#FFFFFF45'}`,background:'#2B2A2EDD',boxShadow:'0 30px 80px #0006',transform:`translateX(${(enter-1)*40}px)`,opacity:enter*(active?1:0.55)}}><Img src={staticFile(R+icon)} style={{width:200,height:200,flexShrink:0,filter:'invert(16%) sepia(92%) saturate(3500%) hue-rotate(331deg)'}}/><div style={{fontFamily:yaziTipi,fontWeight:800,fontSize:140,lineHeight:1.08,color:'white'}}>{title}</div></div>})}
 </AbsoluteFill>};
export const GuncS7:React.FC = () => {const f=useCurrentFrame();const words=[['BULUT','YOK',78],['ABONELİK','YOK',91],['BEKLEME','YOK',119]] as const;const entrance=(at:number)=>lerp(f,at,at+5,0,1);const modelLines=['Depth Anything V2 · BootsTAPIR · SAM 2.1 · BiRefNet','LaMa · Z-Image Turbo · Real-ESRGAN · IC-Light · RIFE','Whisper · DeepFilterNet · ACE-Step · Magenta RT','Gemma 4 · Qwen 3.5 · BGE-M3 · OpenCV'];const lowerEntrance=(line:number)=>lerp(f,line*3,line*3+6,0,1);return <AbsoluteFill style={{background:renk.siyah}}>{video('studyo-orbit.mov',{filter:'blur(18px) brightness(.32)',transform:'scale(1.05)'})}
 <div style={{position:'absolute',top:930,left:130,right:130,textAlign:'center',fontFamily:yaziTipi,fontWeight:800,color:'white'}}>
 <div style={{fontSize:280,display:'flex',alignItems:'center',justifyContent:'center',gap:45,opacity:entrance(3),transform:`scale(${1.15-.15*entrance(3)})`}}><Img src={staticFile(R+'cpu.svg')} style={{width:205,height:205,filter:'invert(16%) sepia(92%) saturate(3500%) hue-rotate(331deg)'}}/>YEREL</div>
 {words.map(([a,b,at])=>f>=at&&<div key={a} style={{fontSize:190,lineHeight:1.3,opacity:entrance(at),transform:`scale(${1.15-.15*entrance(at)})`,textShadow}}>{a} <span style={{color:renk.kirmizi}}>{b}</span></div>)}
 </div><div style={{position:'absolute',top:2120,left:100,right:100,textAlign:'center',fontFamily:inter,fontWeight:600,color:'rgba(255,255,255,0.8)'}}><div style={{fontSize:48,letterSpacing:5,color:renk.kirmizi,opacity:lowerEntrance(0),transform:`translateY(${lerp(f,0,6,18,0)}px)`}}>YEREL YAPAY ZEKÂLARIMIZ</div>{modelLines.map((line,i)=><div key={line} style={{fontSize:54,lineHeight:1.4,opacity:lowerEntrance(i+1),transform:`translateY(${lerp(f,(i+1)*3,(i+1)*3+6,18,0)}px)`}}>{line}</div>)}<div style={{marginTop:40,fontSize:48,letterSpacing:5,color:renk.kirmizi,opacity:lowerEntrance(5),transform:`translateY(${lerp(f,15,21,18,0)}px)`}}>YEREL UYGULAMALAR</div><div style={{fontSize:54,lineHeight:1.4,whiteSpace:'nowrap',opacity:lowerEntrance(6),transform:`translateY(${lerp(f,18,24,18,0)}px)`}}>FilmCraft · Remotion · FFmpeg</div><div style={{marginTop:40,fontSize:48,letterSpacing:5,color:'rgba(255,255,255,0.55)',opacity:lowerEntrance(7),transform:`translateY(${lerp(f,21,27,18,0)}px)`}}>BULUTTA: PLAN + SESLENDİRME</div><div style={{fontSize:54,lineHeight:1.4,whiteSpace:'nowrap',opacity:lowerEntrance(8),transform:`translateY(${lerp(f,24,30,18,0)}px)`}}>Claude · Codex · ElevenLabs</div></div></AbsoluteFill>};
export const GuncS8:React.FC = () => {const f=useCurrentFrame();return <AbsoluteFill style={{background:`radial-gradient(circle at 50% 52%,${renk.kirmizi}1C,transparent 46%),${renk.siyah}`,fontFamily:yaziTipi,fontWeight:800,color:'white',textAlign:'center'}}>
 <div style={{position:'absolute',top:1240,left:60,right:60,fontSize:205,lineHeight:1.17}}>MARKANIZ İÇİN<br/><span style={{color:renk.kirmizi}}>NE YAPALIM?</span></div>
 {f>=36&&<div style={{position:'absolute',top:1990,left:0,right:0,fontSize:300,opacity:lerp(f,36,43,0,1)}}>DM<Img src={staticFile(R+'arrow-down.svg')} style={{width:220,height:220,display:'block',margin:'-15px auto',filter:'invert(16%) sepia(92%) saturate(3500%) hue-rotate(331deg)',transform:`translateY(${Math.sin(f/7)*15}px)`}}/></div>}
 {f>=65&&<Img src={staticFile('logo/nexus-bordo-beyaz.webp')} style={{position:'absolute',top:2640,left:630,width:900,objectFit:'contain',opacity:lerp(f,65,90,0,1)}}/>}
 </AbsoluteFill>};

type Word={s:number;e:number;w:string;seg:string};
const allowed=new Set(['derinlik1','derinlik2','takip','sabitleme']);
const words=(zamanlama.kelimeler as Word[]).filter(x=>allowed.has(x.seg)&&!/^\d+\.$/.test(x.w)).map(x=>({...x,w:x.w==='gimballa'?'gimballa':x.w}));
const groups:Word[][]=[];for(const word of words){const last=groups[groups.length-1];if(!last||last.length>=3||last[last.length-1].seg!==word.seg||/[.!?]$/.test(last[last.length-1].w))groups.push([word]);else last.push(word);}
export const GuncAltyazi:React.FC = () => {const f=useCurrentFrame(),t=f/30;const group=groups.find((g,i)=>t>=g[0].s&&t<Math.min(g[g.length-1].e+.3,groups[i+1]?.[0].s??Infinity));if(!group)return null;return <AbsoluteFill style={{pointerEvents:'none'}}><div style={{position:'absolute',top:2450,left:180,right:180,minHeight:240,textAlign:'center',fontFamily:yaziTipi,fontWeight:800,fontSize:120,lineHeight:1.13,color:'white',textShadow,display:'flex',alignItems:'center',justifyContent:'center',flexWrap:'wrap',gap:'0 28px'}}>{group.map((w,i)=><span key={i} style={{color:t>=w.s&&t<w.e?renk.kirmizi:'white'}}>{w.w}</span>)}</div></AbsoluteFill>};
export const GuncTam:React.FC = () => <AbsoluteFill><Series><Series.Sequence durationInFrames={101}><GuncS1/></Series.Sequence><Series.Sequence durationInFrames={99}><GuncS2/></Series.Sequence><Series.Sequence durationInFrames={191}><GuncS3/></Series.Sequence><Series.Sequence durationInFrames={259}><GuncS4/></Series.Sequence><Series.Sequence durationInFrames={195}><GuncS5/></Series.Sequence><Series.Sequence durationInFrames={149}><GuncS6/></Series.Sequence><Series.Sequence durationInFrames={165}><GuncS7/></Series.Sequence><Series.Sequence durationInFrames={125}><GuncS8/></Series.Sequence></Series><Sequence from={0}><GuncAltyazi/></Sequence></AbsoluteFill>;
