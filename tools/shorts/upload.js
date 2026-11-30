// Paste this whole file into the built-in browser's javascript_tool on
// https://studio.youtube.com/channel/UCEB7BoLU5Wx8J6wqorA0z7g/videos/upload?d=ud
// then call:  await up('shorts-YYYY-MM-DD', '<file>.mp4', '<title>', '<description>')
// Files are fetched from that day's branch of Hardik7503/lowlevellabs-site.
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function waitFor(fn,t=30000){const s=Date.now();while(Date.now()-s<t){const v=fn();if(v)return v;await sleep(300);}return null;}
async function setBox(el,text){el.focus();document.execCommand('selectAll',false,null);document.execCommand('insertText',false,text);el.dispatchEvent(new Event('input',{bubbles:true}));await sleep(400);}
async function up(branch,file,title,desc){
  const r=await fetch('https://raw.githubusercontent.com/Hardik7503/lowlevellabs-site/'+branch+'/'+file+'?t='+Date.now());
  if(!r.ok) return {error:'fetch '+r.status};
  const blob=await r.blob();
  const input=await waitFor(()=>[...document.querySelectorAll('ytcp-uploads-file-picker input[type=file]')][0]);
  if(!input) return {error:'no upload dialog (wrong page or upload limit reached?)'};
  const dt=new DataTransfer();dt.items.add(new File([blob],file,{type:'video/mp4'}));input.files=dt.files;
  input.dispatchEvent(new Event('change',{bubbles:true}));
  const t=await waitFor(()=>document.querySelector('ytcp-video-title #textbox'));
  if(!t) return {error:'details form did not open'};
  await sleep(1500);
  await setBox(t,title);
  const d=document.querySelector('ytcp-video-description #textbox'); await setBox(d,desc);
  const got={size:blob.size,title:t.textContent.trim()===title,desc:d.textContent.length};
  document.body.click();
  const kid=await waitFor(()=>document.querySelector('tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]'));kid.click();await sleep(600);
  for(let i=0;i<3;i++){document.querySelector('ytcp-uploads-dialog #next-button').click();await sleep(1800);}
  const pub=await waitFor(()=>document.querySelector('tp-yt-paper-radio-button[name="PUBLIC"]'));pub.click();await sleep(800);
  got.public=pub.getAttribute('aria-checked')==='true';
  if(got.public && got.title && got.desc>50){
    for(let k=0;k<3;k++){ const b=document.querySelector('ytcp-uploads-dialog #done-button'); if(!b) break; b.click(); await sleep(3000);
      if(document.querySelector('ytcp-video-share-dialog, ytcp-uploads-still-processing-dialog')) break; }
  }
  await sleep(2000);
  got.links=[...new Set([...document.querySelectorAll('a')].map(a=>a.href).filter(h=>h.includes('/shorts/')).map(h=>h.split('?')[0]))];
  return got;
}
