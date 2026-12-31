'use strict';
'require view';
'require uci';
'require rpc';
'require cortex.set as set';
const status=rpc.declare({object:'c6.mesh',method:'status'});
return view.extend({
 load:()=>Promise.all([set.useStyles(),uci.load('wireless'),L.resolveDefault(status(),{})]),
 render([,,caps]) {
  const radios=uci.sections('wireless','wifi-device');
  const s=uci.get('wireless','c6_mesh')||{};
  const form=new set.Form();
  form.check('enabled',_('Enable mesh backhaul'),s.disabled==='0',_('Connect compatible OpenWrt nodes using 802.11s'));
  form.select('device',_('Radio'),s.device||radios[0]?.['.name'],radios.map(r=>[r['.name'],r.band==='5g'?'5 GHz':'2.4 GHz']));
  form.input('id',_('Mesh ID'),s.mesh_id||'cortex-mesh',{validate:v=>v.length<1||v.length>32?_('Use 1–32 characters.'):null});
  form.input('key',_('Mesh password'),s.key||'',{type:'password',validate:(v,a)=>a.enabled&&(v.length<8||v.length>63)?_('Use 8–63 characters.'):null});
  form.input('channel',_('Channel'),uci.get('wireless',s.device||radios[0]?.['.name'],'channel')||'36',{validate:v=>!/^\d+$/.test(v)||+v<1||+v>196?_('Choose a valid fixed channel for this band.'):null});
  return E('div',{'class':'u-set'},[
   set.box(_('OpenWrt Mesh'),'network',[
    set.info(_('Experimental 802.11s backhaul. This does not join TP-Link OneMesh, EasyMesh or Deco. All mesh peers must use the same mesh ID, SAE password, band and fixed channel.')),
    E('p',{'class':'u-muted'},[caps.simulated?_('Simulator: mesh configuration is available for testing; no radio or peer is connected.'):caps.supported?_('The installed driver reports mesh support. Validate the selected radio and peers before deployment.'):_('Mesh support has not been confirmed by the radio driver. Enablement is blocked until the driver reports support.')]),
    set.info(_('The backhaul joins LAN. Use this router as the only DHCP server, disable DHCP on satellite bridges, and avoid a parallel Ethernet path unless you configure loop prevention. Channel changes also affect access points on this radio.')),
    set.editor({flat:true,form,save:v=>{
     if(v.enabled&&!caps.supported)throw new Error(_('The driver has not confirmed mesh support.'));
     if(!uci.get('wireless','c6_mesh'))uci.add('wireless','wifi-iface','c6_mesh');
     for(const [k,value] of Object.entries({device:v.device,mode:'mesh',network:'lan',mesh_id:v.id,encryption:'sae',key:v.key,mesh_fwding:'1',disabled:v.enabled?'0':'1'}))set.put('wireless','c6_mesh',k,value);
     set.put('wireless',v.device,'channel',v.channel);
    }})
   ])]);
 },handleSave:null,handleSaveApply:null,handleReset:null
});
