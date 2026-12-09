import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {renk, yaziTipi} from '../marka';
const golge = '0 10px 40px rgba(0,0,0,0.75), 0 2px 8px rgba(0,0,0,0.6)';
export const GuncKapak: React.FC = () => <AbsoluteFill style={{background:'#09090B'}}>
  <Img src={staticFile('guncelleme/kapak-arka.png')} style={{width:'100%',height:'100%',objectFit:'cover',transform:'scale(1.11)',transformOrigin:'50% 0%'}}/>
  <AbsoluteFill style={{background:'linear-gradient(180deg,#09090BE0 0%,#09090B80 30%,transparent 48%,transparent 75%,#09090BB0 100%)'}}/>
  <div style={{position:'absolute',top:720,left:100,right:100,textAlign:'center',fontFamily:yaziTipi,fontWeight:800,fontSize:205,lineHeight:1.08,color:renk.beyaz,textShadow:golge}}>
    <div>SİSTEM</div><div style={{color:renk.kirmizi}}>GÜNCELLEMESİ</div>
  </div>
  <div style={{position:'absolute',top:1330,left:0,right:0,textAlign:'center',fontFamily:yaziTipi,fontWeight:700,fontSize:96,color:renk.beyaz,textShadow:golge}}>Fotoğraf artık hareket ediyor</div>
</AbsoluteFill>;
