'use strict';
'require view';
'require rpc';
'require ui';
'require poll';
'require cortex.set as set';
const check = rpc.declare({object:'c6.updates', method:'check'});
const stage = rpc.declare({object:'c6.updates', method:'stage'});
const cancel = rpc.declare({object:'c6.updates', method:'cancel'});
const install = rpc.declare({object:'c6.updates', method:'install', params:['sha256']});
const unavailable = {can_install:false, update:{state:'error', message:'The OTA helper could not be reached.'}};
return view.extend({
 load: () => Promise.all([set.useStyles(), L.resolveDefault(check(), unavailable)]),
 render([,initial]) {
  const state = E('div',{'role':'status'},[]);
  const buttons = E('div',{'class':'u-slinks'},[]);
  const demo = initial.simulated === true;
  const show = (data) => {
   const r = data.update || data;
   state.replaceChildren(
    E('p',{},[r.message || _('No published update is available.')]),
    E('p',{'class':'u-muted'},[r.version ? `${_('Release')}: ${r.version}` : '']),
    E('p',{'class':'u-muted','style':'overflow-wrap:anywhere'},[r.sha256 ? `SHA-256: ${r.sha256}` : '']));
   if (data.latest_release && r.state === 'idle')
    state.append(E('p',{},[`${_('GitHub reports release')} ${data.latest_release}. ${_('Not verified yet.')}`]));
   buttons.replaceChildren();
   if (demo) {
    buttons.append(E('button',{'class':'btn','click':()=>show(initial)},[_('Check GitHub releases')]));
    buttons.append(E('button',{'class':'btn','click':()=>{
     state.replaceChildren(E('p',{},[_('Demo update staged: no firmware was downloaded or installed.')]),E('button',{'class':'btn','click':()=>show(initial)},[_('Cancel staged demo')]));
    }},[_('Try simulated update staging')]));
    return;
   }
   const busy = ['checking','downloading','installing'].includes(r.state);
   buttons.append(E('button',{'class':'btn','disabled':busy||null,'click':ui.createHandlerFn(this, async () => {
    if (!(await stage())?.accepted) throw Error(_('Could not start the release check.'));
    show({can_install:data.can_install,update:{state:'checking',message:_('Starting signed release check…')}});
   })},[_('Check and stage GitHub update')]));
   if (r.state !== 'ready') return;
   buttons.append(E('button',{'class':'btn','click':ui.createHandlerFn(this,async()=>{
    if (!(await cancel())?.accepted) throw Error(_('Could not cancel staging.'));
    show(await check());
   })},[_('Discard staged update')]));
   if (!data.can_install) {
    state.append(E('p',{},[_('Staging is available. Installation remains locked until a hardware recovery test is recorded.')]));
    return;
   }
   buttons.append(E('button',{'class':'btn cbi-button-positive','click':()=>{
    const confirm = E('input',{type:'checkbox'});
    const apply = E('button',{'class':'btn cbi-button-action','disabled':true,'click':ui.createHandlerFn(this,async()=>{
     if (!confirm.checked) return;
     if (!(await install(r.sha256))?.accepted) throw Error(_('The router did not accept the installation request.'));
     ui.hideModal();
     show({can_install:true,update:{state:'installing',version:r.version,message:_('Installation requested. Leave the router powered on while it reboots.')}});
    })},[_('Install and reboot')]);
    confirm.addEventListener('change',()=>{apply.disabled=!confirm.checked;});
    ui.showModal(_('Install signed firmware?'),[
     E('p',{},[`${_('Release')}: ${r.version}`]),
     E('p',{},[_('This will interrupt your connection. Do not disconnect power or Ethernet.')]),
     E('label',{},[confirm,' ',_('I have a backup, a wired connection and a verified recovery path.')]),
     E('div',{'class':'right'},[E('button',{'class':'btn','click':()=>ui.hideModal()},[_('Cancel')]),' ',apply])
    ]);
   }},[_('Review and install')]));
  };
  show(initial);
  if (!demo) poll.add(async()=>show(await L.resolveDefault(check(), unavailable)),3);
  return E('div',{'class':'u-set'},[set.box(_('Better Firmware Updates'),'download',[
   E('p',{},[_('GitHub code pushes build review artifacts. Only a signed stable release can be installed. Checking and staging never reboot the router.')]),
   state,buttons,
   set.info(demo ? _('Example data only. This emulator cannot download or install firmware.') : _('Installation requires approval and wired recovery verification. There is no unattended installation.')),
   E('a',{'href':'https://github.com/foxcornlab/better-firmware/releases','target':'_blank','rel':'noreferrer'},[_('Releases on GitHub')]),
   E('p',{},[E('a',{'href':L.url('admin/system/flash')},[_('Backup / Flash Firmware (LuCI)')])]),
   E('p',{},[E('a',{'href':'https://github.com/foxcornlab/better-firmware/blob/main/docs/stock-recovery.md','target':'_blank','rel':'noreferrer'},[_('Return to TP-Link stock: illustrated recovery guide')]),
    ' ', _('Open or save the guide before taking the router offline.')])
  ])]);
 },handleSave:null,handleSaveApply:null,handleReset:null
});
