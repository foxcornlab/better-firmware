/* Modified 2026-12-31 for the unofficial Archer C6 Cortex development port; see /usr/share/c6-cortex/NOTICE. */
'use strict';
'require view';
'require rpc';
'require cortex.set as set';
const check=rpc.declare({object:'c6.updates',method:'check'});
return view.extend({
 load:()=>Promise.all([set.useStyles(),L.resolveDefault(check(),{state:'unavailable',message:'Could not check GitHub releases.'})]),
 render([,release]) {
  const state=E('div',{'role':'status'},[]);
  const show=r=>{
   domContent(r);
  };
  const domContent=r=>{
   state.replaceChildren(E('p',{},[r.message||_('No published update is available.')]),E('p',{'class':'u-muted'},[r.version?`${_('Release')}: ${r.version}`:'']));
  };
  show(release);
  const buttons=[E('button',{'class':'btn','click':async()=>{try{show(await check());}catch(e){show({message:_('GitHub could not be reached. Try again later.')});}}},[_('Check GitHub releases')])];
  if(release.simulated)buttons.push(E('button',{'class':'btn','click':()=>{
   state.replaceChildren(E('p',{},[_('Demo update staged: correct C6 profile, compatible layout and example checksum accepted. No firmware was downloaded or installed.')]),E('button',{'class':'btn','click':()=>show(release)},[_('Cancel staged demo')]));
  }},[_('Try simulated update staging')]));
  return E('div',{'class':'u-set'},[set.box(_('Better Firmware Updates'),'download',[
   E('p',{},[_('Better Firmware development build. Updates come from this project’s reviewed GitHub releases.')]),
   state,E('div',{'class':'u-slinks'},buttons),
   set.info(_('OTA installation is not enabled in this development build. Release signing, on-device verification and a hardware recovery test must be completed before enabling installation. Checking releases never flashes firmware.')),
   E('a',{'href':'https://github.com/foxcornlab/better-firmware','target':'_blank','rel':'noreferrer'},[_('Source code and releases on GitHub')]),
   E('p',{},[E('a',{'href':L.url('admin/system/flash')},[_('Backup / Flash Firmware (LuCI)')])])
  ])]);
 },handleSave:null,handleSaveApply:null,handleReset:null
});
