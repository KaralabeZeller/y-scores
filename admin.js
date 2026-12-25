// Local preferences never alter device settings or platform assignments.
const uiCopy={
en:{teamOrientation:'Team orientation',swapTeams:'Swap teams on the physical scoreboard',swapTeamsHelp:'Swap the Pi scoreboard sides for the court-facing view. The stream and protocol keep their original team order. This preview shows the physical scoreboard.',deviceAdministration:'Device administration',appearance:'Appearance',systemTheme:'System',lightTheme:'Light',darkTheme:'Dark',lockDevice:'Lock',loginTitle:'Device access',loginHelp:'Enter the six-digit admin PIN for this scoreboard.',adminPin:'Admin PIN',unlockDevice:'Unlock device',localAccessHelp:'Local access works without a Y-Sports account. Use the PIN shown on the display during first-time setup.',deviceNavigation:'Device navigation',operationGroup:'Operation',configurationGroup:'Configuration',maintenanceGroup:'Maintenance',displayNav:'Display',manualNav:'Manual controls',networkNav:'Network',deviceNav:'Device',accountNav:'Y-Sports account',softwareNav:'Software',localDevice:'Local device',setupSteps:'Setup steps',previewAlt:'Current LED display preview',brightnessHelp:'Adjust the physical panels. The preview stays at full brightness.',brightnessLabel:'Brightness',timezoneHelp:'The local time used for scheduled display content.',timezoneLabel:'Timezone',manualInactiveHelp:'Select Manual in Display and save to take local control. Basic setup is available before starting.',openDisplay:'Open display settings',sportHelp:'Handball is currently supported.',teamNames:'Team names',matchClock:'Match clock',timeoutsAndPenalties:'Timeouts and penalties',clockCorrection:'Clock correction',connectionTitle:'Connection',wifiTitle:'Wi-Fi',wifiHelp:'Join a new network or update the saved password.',recoveryHotspot:'Pi hotspot',recoveryHotspotHelp:'A dedicated setup network is available when saved connections fail.',hotspotCredentials:'Show hotspot access details',ethernetContinue:'Already connected? Continue with this connection.',continueDevice:'Continue to device',deviceNameHelp:'Use a recognizable name, such as the venue and court.',saveBeforeContinue:'Save this device’s name before continuing.',continueAccount:'Continue to account',enableConnection:'Enable Y-Sports connection',optionalAccount:'Account pairing is optional. You can link an account later.',installedSoftware:'Installed software',updateAvailability:'Update availability',updateAvailabilityHelp:'Defer activation during an event. The current display continues running.',updateProgress:'Update progress',updaterEnabled:'Remote updater ready',updaterDisabled:'Updater unavailable',deviceConnected:'Device connected',deviceStarting:'Display starting',deviceLost:'Connection lost',softwareVersion:'Version',saveIdentity:'Save device name',accountTitle:'Y-Sports account',finishSetup:'Finish setup',accountHelp:'Generate a temporary pairing PIN and enter it under Devices in Y-Sports management. The first account to redeem it owns this device. The local admin PIN stays on the Pi.',credentialRecoveryHelp:'In Y-Sports, an administrator opens Management → Devices → this device and generates a recovery code. Enter its twelve digits here, then pair the device again. Device identity and local settings are preserved.',platformControlHelp:'Matches, courts and schedules are assigned in Y-Sports. A saved local backup remains active until you return to platform control.',newIntro:'Connect to a network, name this device, then optionally link your Y-Sports account.',wizard:'Set up your scoreboard',viewDescriptions:{display:'Monitor the output and adjust the local display settings.',manual:'Run a handball match locally when platform control is unavailable.',network:'Connect the Pi to a network or host a Wi-Fi hotspot for cameras and setup.',device:'Identify this scoreboard in the venue and in Y-Sports.',account:'Pair this device and manage its platform connection.',software:'Review the installed version and control when updates can activate.'}},
es:{teamOrientation:'Orientación de los equipos',swapTeams:'Intercambiar equipos en el marcador físico',swapTeamsHelp:'Intercambia los lados del marcador Pi orientado hacia la cancha. La transmisión y el acta conservan su orden original. Esta vista previa muestra el marcador físico.',deviceAdministration:'Administración del dispositivo',appearance:'Apariencia',systemTheme:'Sistema',lightTheme:'Claro',darkTheme:'Oscuro',lockDevice:'Bloquear',loginTitle:'Acceso al dispositivo',loginHelp:'Introduce el PIN de administración de seis dígitos de este marcador.',adminPin:'PIN de administración',unlockDevice:'Desbloquear dispositivo',localAccessHelp:'El acceso local funciona sin una cuenta de Y-Sports. En la primera configuración, usa el PIN que aparece en la pantalla.',deviceNavigation:'Navegación del dispositivo',operationGroup:'Operación',configurationGroup:'Configuración',maintenanceGroup:'Mantenimiento',displayNav:'Pantalla',manualNav:'Control manual',networkNav:'Red',deviceNav:'Dispositivo',accountNav:'Cuenta Y-Sports',softwareNav:'Software',localDevice:'Dispositivo local',setupSteps:'Pasos de configuración',previewAlt:'Vista previa de la pantalla LED actual',brightnessHelp:'Ajusta los paneles físicos. La vista previa conserva todo el brillo.',brightnessLabel:'Brillo',timezoneHelp:'La hora local utilizada para el contenido programado.',timezoneLabel:'Zona horaria',manualInactiveHelp:'Selecciona Manual en Pantalla y guarda para tomar el control local. Puedes preparar los ajustes antes de empezar.',openDisplay:'Abrir ajustes de pantalla',sportHelp:'Actualmente se admite balonmano.',teamNames:'Nombres de los equipos',matchClock:'Reloj del partido',timeoutsAndPenalties:'Tiempos muertos y sanciones',clockCorrection:'Corrección del reloj',connectionTitle:'Conexión',wifiTitle:'Wi-Fi',wifiHelp:'Conéctate a otra red o actualiza la contraseña guardada.',recoveryHotspot:'Red de configuración',recoveryHotspotHelp:'Una red de configuración dedicada está disponible si fallan las conexiones guardadas.',hotspotCredentials:'Mostrar los datos de acceso',ethernetContinue:'¿Ya tienes conexión? Continúa con ella.',continueDevice:'Continuar al dispositivo',deviceNameHelp:'Usa un nombre reconocible, como la sede y la cancha.',saveBeforeContinue:'Guarda el nombre antes de continuar.',continueAccount:'Continuar a la cuenta',enableConnection:'Activar conexión con Y-Sports',optionalAccount:'La vinculación es opcional. Puedes asociar una cuenta después.',installedSoftware:'Software instalado',updateAvailability:'Disponibilidad de actualizaciones',updateAvailabilityHelp:'Aplaza la activación durante un evento. La pantalla actual sigue funcionando.',updateProgress:'Progreso de actualización',updaterEnabled:'Actualizador remoto listo',updaterDisabled:'Actualizador no disponible',deviceConnected:'Dispositivo conectado',deviceStarting:'Iniciando pantalla',deviceLost:'Conexión perdida',softwareVersion:'Versión',saveIdentity:'Guardar nombre',accountTitle:'Cuenta Y-Sports',finishSetup:'Finalizar configuración',accountHelp:'Genera un PIN temporal e introdúcelo en Dispositivos en Y-Sports. La primera cuenta que lo canjee será la propietaria. El PIN local de administración permanece en la Pi.',credentialRecoveryHelp:'En Y-Sports, un administrador abre Administración → Dispositivos → este dispositivo y genera un código. Introduce los doce dígitos y vuelve a vincularlo. Se conservan la identidad y los ajustes locales.',platformControlHelp:'Los partidos, canchas y calendarios se asignan en Y-Sports. El respaldo local guardado sigue activo hasta volver al control de la plataforma.',newIntro:'Conéctate a una red, pon nombre al dispositivo y vincula tu cuenta de Y-Sports si quieres.',wizard:'Configura tu marcador',updatesHelp:'Solicita actualizaciones en Y-Sports. Aplaza la activación aquí durante un evento local.',updatesDisabled:'Las actualizaciones remotas no están configuradas.',deferredLabel:'Aplazadas hasta',viewDescriptions:{display:'Supervisa la salida y ajusta la pantalla local.',manual:'Controla un partido de balonmano localmente si la plataforma no está disponible.',network:'Administra la conexión local y la red de configuración.',device:'Identifica este marcador en la sede y en Y-Sports.',account:'Vincula el dispositivo y administra su conexión con la plataforma.',software:'Consulta la versión instalada y decide cuándo activar actualizaciones.'}}
};
Object.assign(uiCopy.en,{startPrepared:'Start local recording for this match',startPreparedConfirm:'Archive the current local game and begin recording this fixture?',finishAssigned:'Finish and upload final score',finishConfirm:'Finish this game and submit the displayed score to Y-Sports?',uploadProgress:'Events uploaded'});
Object.assign(uiCopy.es,{startPrepared:'Iniciar el acta local de este partido',startPreparedConfirm:'Archivar el partido local actual e iniciar este partido?',finishAssigned:'Finalizar y subir el resultado',finishConfirm:'Finalizar este partido y enviar el marcador a Y-Sports?',uploadProgress:'Eventos enviados'});
Object.assign(uiCopy.en,{preparedRoster:'Prepared match roster',noPreparedRoster:'No roster has been saved on this device.'});
Object.assign(uiCopy.es,{preparedRoster:'Plantilla del partido preparada',noPreparedRoster:'No hay ninguna plantilla guardada en este dispositivo.'});
Object.assign(uiCopy.en,{gameHistory:'Local match history',moreGames:'Older games',journal:'Event record',currentGame:'Current'});
Object.assign(uiCopy.es,{gameHistory:'Historial local de partidos',moreGames:'Partidos anteriores',journal:'Registro de eventos',currentGame:'Actual'});
Object.assign(uiCopy.en,{friendlyDesk:'Friendly game controls',showOverlay:'Show OBS browser source URL'});
Object.assign(uiCopy.es,{friendlyDesk:'Controles de amistoso',showOverlay:'Mostrar URL de fuente de navegador para OBS'});
Object.assign(uiCopy.en,{displayClockTime:'Display time (mm:ss)',clockEditHelp:'Enter the exact time to display, within the configured period. Pause the clock and end any timeout first.',resetClock:'Reset clock',cancelReset:'Cancel',confirmReset:'Confirm reset',resetMatchTitle:'Reset match',resetClockQuestion:'Reset the clock to the start of this period? Goals, penalties and timeout counts will be kept.',resetQuestion:'Reset the whole match? Goals, penalties, timeout counts and the clock will be cleared. Team names and match settings will be kept.',clockRange:'The display time must be between 00:00 and ',periodLimit:'Period length',invalidClock:'Enter a time as mm:ss.'});
Object.assign(uiCopy.es,{displayClockTime:'Tiempo en pantalla (mm:ss)',clockEditHelp:'Introduce el tiempo exacto dentro del periodo configurado. Pausa el reloj y finaliza cualquier tiempo muerto primero.',resetClock:'Reiniciar reloj',cancelReset:'Cancelar',confirmReset:'Confirmar reinicio',resetMatchTitle:'Reiniciar partido',resetClockQuestion:'¿Reiniciar el reloj al inicio de este periodo? Se conservan los goles, las sanciones y los tiempos muertos.',resetQuestion:'¿Reiniciar todo el partido? Se borrarán goles, sanciones, tiempos muertos y reloj. Se conservarán los nombres y los ajustes.',clockRange:'El tiempo debe estar entre 00:00 y ',periodLimit:'Duración del periodo',invalidClock:'Introduce un tiempo como mm:ss.'});
Object.assign(uiCopy.en,{adminAddressTitle:'Admin addresses',adminAddressHelp:'Use a numeric address from the same local network. Hostname discovery depends on your device and network.',optionalHostname:'Optional hostname'});
Object.assign(uiCopy.es,{adminAddressTitle:'Direcciones de administración',adminAddressHelp:'Usa una dirección numérica desde la misma red local. El nombre depende de tu dispositivo y de la red.',optionalHostname:'Nombre opcional'});
let activeView='display',navigationReady=false,confirmationVisible=false;
const views=['display','manual','video','network','device','account','software'];
const themePreference=localStorage.getItem('yscores-theme');
const initialTheme=['system','light','dark'].includes(themePreference)?themePreference:'system';
document.documentElement.dataset.theme=initialTheme;
document.getElementById('theme').value=initialTheme;
document.getElementById('theme').onchange=e=>{
  document.documentElement.dataset.theme=e.target.value;
  localStorage.setItem('yscores-theme',e.target.value);
};
function renderNavigation(requested,focus=false){
  const previousView=navigationReady?activeView:null;

  if(!setupState)return;
  const onboarding=!setupState.identity.setupComplete;
  $('cameraNav').hidden=onboarding||!setupState.reolink;
  const allowed=onboarding?['network','device','account']:setupState.reolink?[...views,'reolink']:views;
  if(!navigationReady){activeView=location.hash.slice(1)|| (onboarding?'network':'display');navigationReady=true}
  if(requested)activeView=requested;
  if(!allowed.includes(activeView))activeView=onboarding?'network':'display';
  if(onboarding&&activeView==='account'&&!setupState.identity.locked)activeView='device';
  if(setupState.network.confirmationRequired&&!confirmationVisible)activeView='network';
  if(activeView==='manual'&&previousView!=='manual')setTimeout(refreshRoster,0);
  if(activeView==='network'&&previousView!=='network')setTimeout(refreshRadios,0);
  confirmationVisible=!!setupState.network.confirmationRequired;
  document.body.dataset.onboarding=String(onboarding);
  $('setupPanel').hidden=!onboarding;$('setupPath').hidden=!onboarding;
  document.querySelectorAll('[data-setup-only]').forEach(el=>el.hidden=!onboarding);
  document.querySelectorAll('[data-page]').forEach(el=>el.hidden=el.dataset.page!==activeView);
  document.querySelectorAll('[data-view]').forEach(button=>{
    button.disabled=!allowed.includes(button.dataset.view)||(onboarding&&button.dataset.view==='account'&&!setupState.identity.locked);
    if(button.dataset.view===activeView)button.setAttribute('aria-current','page');else button.removeAttribute('aria-current');
  });
  if(activeView!=='reolink')window.reolinkPanel?.stopCamera();
  else if(previousView!=='reolink')loadCameraPanel();
  const copy=setupCopy[language];
  $('pageTitle').textContent=copy[activeView+'Nav'];$('pageDescription').textContent=copy.viewDescriptions[activeView];
  $('headerDeviceName').textContent=setupState.identity.name||'Y-Scores';
  if(!onboarding&&previousView!==activeView&&matchMedia('(max-width:700px)').matches){
    const tab=document.querySelector('.nav-item[aria-current="page"]');
    const strip=tab.parentElement;
    strip.scrollLeft+=tab.getBoundingClientRect().left-strip.getBoundingClientRect().left
      -(strip.clientWidth-tab.offsetWidth)/2;
  }
  if(location.hash!=='#'+activeView)history.replaceState(null,'','#'+activeView);
  if(activeView!=='video'&&previewController)stopPreview();
  $('vPreview').textContent=previewController?copy.vStopPreview:copy.vPreview;
  if(activeView==='video'&&focus)refreshVideo();
  if(activeView!=='network')$('hotspotAccess').open=false;
  renderGuide();
  if(focus)$('pageTitle').focus({preventScroll:true});
}
document.querySelectorAll('[data-view]').forEach(button=>button.onclick=()=>{
  delete $('setupFeedback').dataset.i18n;$('setupFeedback').textContent='';
  if(location.hash==='#'+button.dataset.view)renderNavigation(button.dataset.view,true);else location.hash=button.dataset.view;
});
window.addEventListener('hashchange',()=>renderNavigation(location.hash.slice(1),true));

window.addEventListener('error',e=>{document.getElementById('loginError').textContent=e.message});
const $=id=>document.getElementById(id);let mode='',modeDirty=false,initialized=false,polling=false,platformAvailable=false,manualState=null,manualBusy=false,manualActive=false,manualSetupDirty=false,clockEditorDirty=false;
let recoveryBusy=false;let csrfToken='',setupState=null,setupPolling=false,language=localStorage.getItem('yscores-language')==='es'?'es':'en';
let retrySession='', retrying=0;
async function api(path,body){
  const write=body!==undefined, session=csrfToken, options={cache:'no-store'};
  const replay=write&&session&&session===retrySession&&!['/api/login','/api/logout','/api/admin-pin'].includes(path);
  const retries=write&&!replay?0:2;
  if(write){
    options.method='POST';
    options.headers={'Content-Type':'application/json','X-Scoreboard-Request':'1','X-Scoreboard-CSRF':session};
    options.body=JSON.stringify(body);
    if(replay)options.headers['X-Scoreboard-Request-ID']=Array.from(crypto.getRandomValues(new Uint8Array(16)),
      n=>n.toString(16).padStart(2,'0')).join('');
  }
  const c=setupCopy[language], notice=$('retryStatus'), started=Date.now();
  let shown=false;
  try{
    for(let attempt=0;attempt<=retries;attempt++){
      if(attempt){
        if(!shown){shown=true;retrying++}
        notice.textContent=c.retrying+' '+attempt+'/'+retries;
        notice.hidden=false;
        await new Promise(resolve=>setTimeout(resolve,attempt===1?500:1500));
        if(session!==csrfToken||Date.now()-started>90000)break;
      }
      const controller=new AbortController();
      const timer=setTimeout(()=>controller.abort(),write?25000:10000);
      let response,value;
      try{
        response=await fetch(path,{...options,signal:controller.signal});
        value=await response.json();
      }catch(error){
        if(!['TypeError','AbortError','SyntaxError'].includes(error.name))throw error;
        if(response?.status===401){lock();throw Error(c.deviceLost)}
        continue;
      }finally{clearTimeout(timer)}
      if(response.status===503&&value.pending)continue;
      if(!write&&[502,503,504].includes(response.status))continue;
      if(!response.ok){
        if(response.status===401)lock();
        throw Error(value.error||c.deviceLost);
      }
      if(value.csrfToken)csrfToken=value.csrfToken;
      if(path==='/api/session')retrySession=value.retryIds?csrfToken:'';
      return value;
    }
    throw Error(write?c.unconfirmed:c.deviceLost);
  }finally{
    if(shown&&--retrying===0)notice.hidden=true;
  }
}
function lock(){$('pinForm').reset();$('pinFeedback').textContent='';clearHotspotCode();builtinEditing=false;builtInRadio=null;chooseRadio(false);$('hotspotAccess').open=false;$('networkForm').reset();usbEditing=false;usbRadio=null;resetUsbForm();clearWifiScan();resetVideo();++rosterRequest;prepared=null;expectsRoster=false;rosterKey='';$('protocolCard').hidden=true;$('protocolTitle').textContent='';document.querySelectorAll('.protocol-player').forEach(el=>el.remove());teamLanguage=null;$('preparedRoster').open=false;$('rosterContents').replaceChildren();$('gameHistory').open=false;$('gameHistoryList').replaceChildren();$('overlayUrl').value='';$('overlayUrl').hidden=true;if($("resetDialog").open)$("resetDialog").close();pendingReset=null;initialized=false;csrfToken='';setupState=null;navigationReady=false;$('headerDeviceName').textContent='Y-Scores';document.body.removeAttribute('data-onboarding');$('pairingPin').textContent='';$('pairingExpiry').textContent='';$('app').hidden=true;$('login').hidden=false;$('logout').hidden=true}
function option(select,value,label){const item=document.createElement('option');item.value=value;item.textContent=label;select.append(item)}
let resuming=false;
function renderOwnership(s){
  const es=language==='es',available=s.platform_available===true;
  const local=s.local_takeover||(s.local_selection&&!s.platform_assignment);
  const controlled=available&&!local;
  $('platformGate').hidden=true;
  $('controlOwner').textContent=local?(es?'Control local':'Local control'):controlled?'Y-Sports':(es?'Sin conexión':'Offline');
  $('resumePlatform').disabled=resuming||!available||controlled;
  $('resumePlatform').textContent=controlled?(es?'Control de Y-Sports activo':'Y-Sports control active'):setupCopy[language].resumePlatform;
  $('resumeHint').textContent=!available?(es?'Vincula la Pi y comprueba la conexión de la cuenta.':'Pair this Pi and check the account connection to enable Y-Sports control.'):
    controlled?(s.platform_assignment?(es?'La pantalla sigue la asignación de Y-Sports.':'The board follows the Y-Sports assignment.'):(es?'Asigna una cancha o partido en Y-Sports.':'Waiting for a court or match assignment in Y-Sports.')):
    (es?'Se pausa el reloj manual y se libera el control local de inmediato.':'This pauses the manual clock and releases local control immediately.');
  $('connectPlatform').hidden=available;
  if(!modeDirty)chooseMode(s.local_takeover?s.config.mode:'');
}
function chooseMode(value){mode=['manual','logo','blank'].includes(value)?value:'';document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mode===mode))}
async function init(state){const c=state.config;platformAvailable=state.platform_available===true;chooseMode(state.local_takeover?c.mode:'');modeDirty=false;$('swapTeams').checked=c.swap_teams===true;$('brightness').value=Math.round(c.brightness*100);$('brightnessValue').textContent=$('brightness').value+'%';if(!Array.from($('timezone').options).some(o=>o.value===c.timezone))option($('timezone'),c.timezone,c.timezone);$('timezone').value=c.timezone}
async function refreshStatus(){if(polling)return;polling=true;try{const s=await api('/api/status');const becameAvailable=updatePlatformGate(s.platform_available===true);renderOwnership(s);expectsRoster=!!s.platform_assignment?.baseAssignment?.offlineRoster;renderManual(s.manual,s.local_takeover&&s.config.mode==='manual');$('connection').textContent=s.frame_age!==null&&s.frame_age<3?setupCopy[language].deviceConnected:setupCopy[language].deviceStarting;$('connection').dataset.state=s.hardware_error?'error':s.frame_age!==null&&s.frame_age<3?'ready':'starting';$('sidebarVersion').textContent=setupCopy[language].softwareVersion+' '+s.installedVersion;$('activeMode').textContent=setupCopy[language].modeLabels[s.effective_mode||s.config.mode]||'—';$('activeTeams').textContent=s.match?s.match.teams.map(t=>t.name).join(' vs '):'—';$('activeStatus').textContent=s.match?.status||setupCopy[language].ready;const c=setupCopy[language];const a=s.platform_assignment;$('assignmentStatus').textContent=s.local_takeover?c.localBackup:(a?.baseAssignment?c.assignmentKinds[a.baseAssignment.kind]||c.platformAssigned:c.waitingAssignment);$('assignmentContent').textContent=a?.baseAssignment?(c.assignmentKinds[a.baseAssignment.kind]||c.platformAssigned)+(s.match&&!s.local_takeover?' · '+s.match.teams.map(t=>t.name).join(' vs '):''):'';$('runtimeError').textContent=s.hardware_error||s.error||'';const u=s.updateStatus;
$('installedVersion').textContent=s.installedVersion||'—';
renderDisplayTest(s.display_test);
$('updaterBadge').textContent=u?.enabled?c.updaterEnabled:c.updaterDisabled;
$('updateState').textContent=(u?.enabled?(c.updateStates[u.state]||c.ready):c.updatesDisabled)+(s.deferredUntil?' · '+c.deferredLabel+' '+new Date(s.deferredUntil).toLocaleString(language):'');
$('updateProgress').hidden=!u?.enabled||['READY','UNAVAILABLE','SUCCEEDED','FAILED','CANCELLED','EXPIRED','ROLLED_BACK'].includes(u.state);
$('updateProgress').value=u?.progressPercent||0;
['deferHour','deferDay','resumeUpdates'].forEach(id=>$(id).disabled=!u?.enabled);
$('preview').src='/api/preview.png?t='+Date.now();if(initialized&&becameAvailable)await init(s);if(!initialized){await api('/api/session');initialized=true;await refreshSetup();await init(s)}
if(initialized){$('app').hidden=false;$('login').hidden=true;$('logout').hidden=false;}
}catch(e){if(!initialized){$('app').hidden=true;$('logout').hidden=true;if($('login').hidden)$('loginError').textContent=setupCopy[language].deviceLost;$('login').hidden=false}else{$('connection').textContent=setupCopy[language].deviceLost;$('connection').dataset.state='error';$('runtimeError').textContent=e.message}}finally{polling=false}}
const login=async e=>{e.preventDefault();try{await api('/api/login',{pin:$('pin').value});$('pin').value='';$('loginError').textContent='';await refreshStatus()}catch(e){$('loginError').textContent=e.message}};
$('logout').onclick=async()=>{try{await api('/api/logout',{});lock()}catch(e){$('runtimeError').textContent=e.message}};
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>{chooseMode(b.dataset.mode);modeDirty=true;$('feedback').dataset.i18n='backupPending';$('feedback').textContent=setupCopy[language].backupPending});
$('brightness').oninput=()=>{$('brightnessValue').textContent=$('brightness').value+'%'};
const applySettings=async e=>{e.preventDefault();$('apply').disabled=true;$('feedback').classList.remove('error');delete $('feedback').dataset.i18n;$('feedback').textContent='…';try{await api('/api/config',{...(modeDirty?{mode}:{}),brightness:Number($('brightness').value)/100,swap_teams:$('swapTeams').checked,timezone:$('timezone').value});modeDirty=false;$('feedback').dataset.i18n='saved';$('feedback').textContent=setupCopy[language].saved;await refreshStatus()}catch(e){$('feedback').classList.add('error');$('feedback').textContent=e.message}finally{$('apply').disabled=false}};
$('loginForm').onsubmit=login;
$('pinForm').onsubmit=async e=>{
  e.preventDefault();
  const c=setupCopy[language], feedback=$('pinFeedback');
  if($('newPin').value!==$('repeatPin').value){feedback.textContent=c.pinMismatch;return}
  try{
    await api('/api/admin-pin',{current:$('currentPin').value,new:$('newPin').value});
    lock();
    $('pin').focus();
    $('loginError').textContent=c.pinChanged;
  }catch(error){feedback.textContent=error.message}
};
$('settings').onsubmit=applySettings;


const setupCopy={en:{softwareUpdates:'Software updates',updatesHelp:'Updates are requested in Y-Sports. Defer activation here during a local event.',deferHour:'Defer 1 hour',deferDay:'Defer 24 hours',resumeUpdates:'Allow updates',updateStates:{READY:'Ready',QUEUED:'Queued',DOWNLOADING:'Downloading',VERIFYING:'Verifying',WAITING_FOR_IDLE:'Waiting for idle',STOPPING:'Stopping display',ACTIVATING:'Activating',HEALTH_CHECK:'Checking display',SUCCEEDED:'Installed',ROLLING_BACK:'Restoring previous version',ROLLED_BACK:'Previous version restored',FAILED:'Update failed',CANCELLED:'Cancelled',EXPIRED:'Expired'},updatesDisabled:'Remote updates are not configured.',deferredLabel:'Deferred until',ledIntensity:'LED intensity',scheduleTimezone:'Schedule timezone',onBoard:'On the board',livePreview:'Live preview',screenLabel:'Screen',matchLabel:'Match',statusLabel:'Status',previewSize:'192 × 64 pixels · preview before panel brightness',platformContentHelp:'Y-Sports management selects platform content. Local settings and manual match state are preserved on this Pi.',modeLabels:{manual:'Manual scoreboard',match:'Match scoreboard',court:'Automatic court',schedule:'Schedule',logo:'Y-Sports logo',blank:'Blank',setup:'Device setup'},ready:'Ready',piRunning:'Pi connected · display running',piStarting:'Pi connected · starting',piLost:'Pi connection lost',localDisplayTitle:'Local backup display',assignmentTitle:'Platform assignment',saveDisplaySettings:'Save display settings',logoMode:'Logo',logoHint:'Brand screen',blankMode:'Blank',blankHint:'Turn the LEDs dark',backupPending:'Apply to use this local backup mode. It will take priority over platform assignments.',localBackup:'Local backup active. Return to platform control when ready.',waitingAssignment:'Waiting for an assignment from Y-Sports management.',platformAssigned:'Assigned from Y-Sports management',scheduleActive:'Displaying the assigned schedule',assignmentKinds:{MATCH:'Following assigned match',COURT:'Following assigned court',SCHEDULE:'Following assigned schedule'},resumePlatform:'Return to platform control',platformControlHelp:'Assign matches, courts and schedules in Y-Sports management. Manual, Logo and Blank are local backup modes and remain active until you return to platform control.',credentialRecoveryTitle:'Recover a revoked credential',credentialRecoveryHelp:'In Y-Sports, an administrator opens Management → All devices → this device and generates a recovery code. Enter that twelve-digit code here. Recovery keeps this device ID and local settings, replaces its revoked secret and clears ownership. Then generate a pairing PIN to link an account again.',recoveryCode:'Twelve-digit recovery code',recoverCredential:'Recover device credential',setupEyebrow:'Device setup',networkTitle:'1. Connection and recovery',networkHelp:'If no saved network connects within 90 seconds, join the setup Wi-Fi below and open the address shown under hotspot access details. Save its details before travelling.',ssid:'Wi-Fi network',scan:'Find networks',wifiPassword:'Wi-Fi password',hiddenSsid:'Hidden network',networkWarning:"Changing Wi-Fi disconnects this page. Join the new network and reopen the board's local address, then confirm within 75 seconds. Otherwise the previous network is restored.",connect:'Connect to Wi-Fi',confirmNetwork:'Confirm this network works',reopenNetwork:'Open setup hotspot',identityTitle:'2. Name this device',deviceName:'Device name',advancedId:'Device ID (advanced)',deviceId:'Unique device ID',idWarning:'Saving locks this ID permanently. Later you can rename the device. Duplicate names are allowed.',saveIdentity:'Save name and identity',accountTitle:'3. Optional Y-Sports account',accountHelp:'Generate a temporary pairing PIN here, then enter it in My devices in Y-Sports management. The first signed-in account redeeming the PIN owns this device. Your local admin PIN stays on the Pi.',generatePin:'Generate pairing PIN',cancelPin:'Cancel pairing',platformEnabled:'Account connection and device status',platformLimit:'Match, court and schedule assignments are managed in Y-Sports. Local Manual, Logo and Blank selections take priority until you return to platform control.',finishSetup:'Finish setup · use local display',wizard:'Connect · Name · Account',saved:'Saved on this device.',newIntro:'First-time setup: connect, save a name, then link your account or use the board locally. The initial admin PIN is only shown physically until setup is finished.',existingIntro:'Settings, local PIN and identity survive network changes and normal software installations.',unpaired:'Not linked to an account',linked:'Linked account: ',expiry:'Pairing PIN expires: ',networkStates:{CHECKING:'Checking saved networks',CONNECTED:'Local network connected',CONNECTING:'Trying new Wi-Fi',AWAITING_CONFIRMATION:'New Wi-Fi connected. Confirm to keep it.',RECOVERING:'Restoring previous network',RECOVERY_HOTSPOT:'Protected setup hotspot active',UNAVAILABLE:'Wi-Fi settings unavailable'}},es:{softwareUpdates:'Actualizaciones de software',updatesHelp:'Solicita actualizaciones en Y-Sports. Aplaza la activación aquí durante un evento local.',deferHour:'Aplazar 1 hora',deferDay:'Aplazar 24 horas',resumeUpdates:'Permitir actualizaciones',updateStates:{READY:'Listo',QUEUED:'En cola',DOWNLOADING:'Descargando',VERIFYING:'Verificando',WAITING_FOR_IDLE:'Esperando inactividad',STOPPING:'Deteniendo la pantalla',ACTIVATING:'Activando',HEALTH_CHECK:'Comprobando la pantalla',SUCCEEDED:'Instalado',ROLLING_BACK:'Restaurando la versión anterior',ROLLED_BACK:'Versión anterior restaurada',FAILED:'Error de actualización',CANCELLED:'Cancelado',EXPIRED:'Caducado'},updatesDisabled:'Las actualizaciones remotas no están configuradas.',deferredLabel:'Aplazadas hasta',ledIntensity:'Intensidad de los LED',scheduleTimezone:'Zona horaria del calendario',onBoard:'En la pantalla',livePreview:'Vista previa en vivo',screenLabel:'Pantalla',matchLabel:'Partido',statusLabel:'Estado',previewSize:'192 × 64 píxeles · vista previa antes de aplicar el brillo',platformContentHelp:'Y-Sports selecciona el contenido de la plataforma. Los ajustes locales y el estado del partido manual se conservan en esta Pi.',modeLabels:{manual:'Marcador manual',match:'Marcador del partido',court:'Cancha automática',schedule:'Calendario',logo:'Logo de Y-Sports',blank:'Blanco',setup:'Configuración del dispositivo'},ready:'Listo',piRunning:'Pi conectada · pantalla funcionando',piStarting:'Pi conectada · iniciando',piLost:'Se perdió la conexión con la Pi',localDisplayTitle:'Pantalla de respaldo local',assignmentTitle:'Asignación de la plataforma',saveDisplaySettings:'Guardar ajustes de pantalla',logoMode:'Logo',logoHint:'Pantalla de marca',blankMode:'Blanco',blankHint:'Apagar los LED',backupPending:'Aplica este modo de respaldo local. Tendrá prioridad sobre las asignaciones remotas.',localBackup:'Respaldo local activo. Vuelve al control de la plataforma cuando quieras.',waitingAssignment:'Esperando una asignación de Y-Sports.',platformAssigned:'Asignado desde Y-Sports',scheduleActive:'Mostrando el calendario asignado',assignmentKinds:{MATCH:'Siguiendo el partido asignado',COURT:'Siguiendo la cancha asignada',SCHEDULE:'Siguiendo el calendario asignado'},resumePlatform:'Volver al control de la plataforma',platformControlHelp:'Asigna partidos, canchas y calendarios en Y-Sports. Manual, Logo y Blanco son modos de respaldo local hasta volver al control de la plataforma.',credentialRecoveryTitle:'Recuperar una credencial revocada',credentialRecoveryHelp:'En Y-Sports, un administrador abre Administración → Todos los dispositivos → este dispositivo y genera un código de recuperación. Introduce aquí los doce dígitos. La recuperación conserva el ID y los ajustes locales, reemplaza el secreto revocado y elimina el propietario. Después genera un PIN de vinculación para asociar una cuenta.',recoveryCode:'Código de recuperación de doce dígitos',recoverCredential:'Recuperar credencial del dispositivo',setupEyebrow:'Configuración del dispositivo',networkTitle:'1. Conexión y recuperación',networkHelp:'Usa Ethernet o la red Wi-Fi preparada durante la instalación. El asistente opcional abre una red protegida cuando las redes guardadas no están disponibles.',ssid:'Red Wi-Fi',scan:'Buscar redes',wifiPassword:'Contraseña Wi-Fi',hiddenSsid:'Red oculta',networkWarning:'Cambiar el Wi-Fi desconecta esta página. Conéctate a la nueva red, abre la dirección local y confirma en 75 segundos. Si no confirmas, se restaura la red anterior.',connect:'Conectar al Wi-Fi',confirmNetwork:'Confirmar que esta red funciona',reopenNetwork:'Abrir red de configuración',identityTitle:'2. Nombre del dispositivo',deviceName:'Nombre del dispositivo',advancedId:'ID del dispositivo (avanzado)',deviceId:'ID único del dispositivo',idWarning:'Al guardar, el ID queda bloqueado. Después puedes cambiar el nombre. Se permiten nombres duplicados.',saveIdentity:'Guardar nombre e identidad',accountTitle:'3. Cuenta Y-Sports opcional',accountHelp:'Genera un PIN temporal aquí e introdúcelo en Mis dispositivos en Y-Sports. La primera cuenta que use el PIN será la propietaria. El PIN de administración permanece en la Pi.',generatePin:'Generar PIN de vinculación',cancelPin:'Cancelar vinculación',platformEnabled:'Conexión de cuenta y estado del dispositivo',platformLimit:'Los partidos, canchas y calendarios se asignan en Y-Sports. Las selecciones locales tienen prioridad hasta volver al control de la plataforma.',finishSetup:'Finalizar · usar pantalla local',wizard:'Conexión · Nombre · Cuenta',saved:'Guardado en este dispositivo.',newIntro:'Primera configuración: conéctate, guarda el nombre y vincula tu cuenta o usa la pantalla localmente. El PIN inicial aparece físicamente hasta finalizar.',existingIntro:'Los ajustes, el PIN local y la identidad se conservan al cambiar la red e instalar el software.',unpaired:'Sin cuenta vinculada',linked:'Cuenta vinculada: ',expiry:'El PIN caduca: ',networkStates:{CHECKING:'Comprobando redes guardadas',CONNECTED:'Red local conectada',CONNECTING:'Probando el nuevo Wi-Fi',AWAITING_CONFIRMATION:'Nuevo Wi-Fi conectado. Confirma para guardarlo.',RECOVERING:'Restaurando la red anterior',RECOVERY_HOTSPOT:'Red de configuración activa',UNAVAILABLE:'Configuración Wi-Fi no disponible'}}};

Object.assign(uiCopy.en,{
  videoNav:'Video',videoMode:'Camera recording',videoOff:'Off',videoMatch:'Automatic',videoAlways:'Continuous',
  videoApply:'Apply mode',videoStatus:'Recorder status',videoHelp:'Automatic follows the assigned match or local game, including breaks. Continuous runs until switched off. Uploads continue in all modes.',
  videoStates:{idle:'Idle',waiting:'Waiting for camera',recording:'Recording',disk:'Mount the recording SSD',low:'Recording paused • low storage',offline:'Recorder unavailable • check installation and service'},
  freeVideo:'GiB free',pendingVideo:'segments pending',localVideo:'Local storage only',retryVideo:'Upload failed • retry scheduled',sendingVideo:'Uploading',readyVideo:'Uploader ready'
});
Object.assign(uiCopy.es,{
  videoNav:'Vídeo',videoMode:'Grabación de cámara',videoOff:'Desactivada',videoMatch:'Automática',videoAlways:'Continua',
  videoApply:'Aplicar modo',videoStatus:'Estado de grabación',videoHelp:'La grabación automática sigue el partido asignado o local, incluidos los descansos. La continua sigue hasta desactivarla. Las subidas continúan en todos los modos.',
  videoStates:{idle:'En espera',waiting:'Esperando cámara',recording:'Grabando',disk:'Conecta el Almacenamiento',low:'Grabación en pausa • poco espacio',offline:'Grabador no disponible • comprueba la instalación y el servicio'},
  freeVideo:'GiB libres',pendingVideo:'segmentos pendientes',localVideo:'Solo almacenamiento local',retryVideo:'Error de subida • se reintentará',sendingVideo:'Subiendo',readyVideo:'Servicio de subida listo'
});
uiCopy.en.viewDescriptions.video='Record locally and transfer completed segments when connected.';
uiCopy.es.viewDescriptions.video='Graba localmente y transfiere los segmentos completos cuando haya conexión.';
Object.assign(uiCopy.en,{
  speedTitle:'Connection speed test',speedLink:'Internet uplink',speedStart:'Run speed test',speedHelp:'Uses about 6 MB of test data with Cloudflare. Results are estimates. Run between matches to avoid competing with uploads.',
  radioTitle:'Wi-Fi monitor',radioHelp:'Five pings per sample to the gateway or hotspot client. Some devices block ping. RX and TX are radio link rates, not internet speed.',
  cameraGuide:'XbotGo Chameleon · RTMP setup',
  cameraSteps:'Connect your phone to the Pi hotspot. In XbotGo, select Live → Platform Streaming → RTMP. Example for court2:',
  cameraLan:'Connect your phone to the same network as the Pi. Select Live → Platform Streaming → RTMP. Example for court2 on your local network:',
  cameraUnavailable:'Waiting for the built-in Wi-Fi address. Check the radio monitor below.',
  cameraKey:'Password / stream key',cameraFull:'Full URL for a single field',
  cameraVerify:'In Video, check that RTMP push uses the same full URL and Continuous is selected. Start the stream and look for Recording and a rising byte count.',
  cameraAP:'Camera hotspot',cameraOn:'Hotspot mode',apAuto:'Automatic recovery',apShared:'Shared Wi-Fi (experimental)',apDedicated:'Dedicated hotspot',
  cameraAPHelp:'Use Automatic recovery to join or change home Wi-Fi. Shared keeps that connection and opens the hotspot on the same channel. Dedicated disconnects home Wi-Fi and uses Ethernet or USB for uploads. Both camera modes allow local admin and RTMP on port 1935.',
  builtinLabel:'Built-in Wi-Fi',usbAbsent:'Plug in a USB Wi-Fi adapter to configure a separate connection.',shareInternet:'Allow hotspot clients to access the internet',
  wifiLost:'Home Wi-Fi lost. Automatic recovery restored.',sharedFailed:'Shared hotspot failed. Automatic recovery restored. Check radio support, channel and subnet.',
  usbTitle:'USB Wi-Fi uplink',usbHelp:'Join a network for uploads without interrupting the camera. The Pi saves the connection after it gets an IP address.',
  vWindows:'Windows shared folder (SMB)',vHost:'PC name or IP',vUser:'Share username',vPassword:'Share password',vShare:'Share/folder',
  vConnect:'Test connection',vUpload:'Test upload',vProbeHint:'Test upload leaves a small test file in the folder. Tests do not save changes or send queued video.',vTesting:'Testing…',vChecked:'Connection successful',vUploaded:'Test file uploaded and verified',
  vSession:'Current recording',vStorage:'Recording storage',vQueue:'Upload queue',vVerified:'verified locally',vParts:'segments',
  vCheck:'Verifying',vMatch:'Match',vUpdated:'Last report',vLast:'Last verified',vCamera:'Camera input',
  vPreview:'Preview video (10 seconds)',vStopPreview:'Stop preview',vConnecting:'Connecting to the saved camera…',vLive:'Saved camera · 10 seconds',
  vBusyPreview:'Another preview is running. Try again shortly.',vNoPreview:'Preview unavailable or interrupted. Check the saved camera and connection, then try again.',
  vCourt:'Court ID',vInput:'Connection',vSource:'Camera or listener URL',
  vAndroid:'Android phone via USB',vAndroidHelp:'Connect one Android phone by data cable, enable USB debugging, authorize this Pi and close the Camera app. Video only.',vWebcam:'USB camera',vUsbNone:'Connect a UVC webcam. A phone must offer USB Webcam mode for this input.',vUsbMissing:'Disconnected',vUsbUpdate:'Start or update the video worker for USB support.',vUsbPick:'Select a camera',vUrlRequired:'Enter the camera URL.',
  vDelivery:'Footage delivery',vDeliveryHelp:'Send original video and match metadata for remote production. Local mode keeps queued files locally. A transfer in progress finishes at its original destination.',
  vBoardName:'Scoreboard name',vInvite:'One-time invitation',vPair:'Pair with PC',vLocal:'Local address · tried first',vExternal:'Public IP or hostname',vPort:'TCP port',
  vPairHelp:'On the PC, open Connect scoreboards and create an invitation. Paste the code here on a trusted network. After pairing, test the upload and save. No camera footage is sent during the test.',
  vPairUpdate:'Start or update the video service on this Pi before enabling Companion delivery.',
  vProvider:'Storage',vExisting:'Existing rclone remote',vBucket:'Bucket and folder',vRemote:'Remote and folder',
  vKey:'Service account key (.json)',vLimit:'Speed limit (512K or 1M)',vSave:'Save video settings',
  vConfirm:'Send all queued footage to this destination?',vSaved:'Settings saved',vApplying:'Waiting for recorder to apply settings',
  vMissing:'Configure the camera below',vInvalid:'Select a valid service account JSON file',vMode:'Mode saved',vStale:'No current data'
});
Object.assign(uiCopy.es,{
  speedTitle:'Prueba de velocidad',speedLink:'Conexión a Internet',speedStart:'Medir velocidad',speedHelp:'Usa unos 6 MB de datos con Cloudflare. Resultados aproximados. Ejecuta entre partidos para no afectar a las subidas.',
  radioTitle:'Monitor Wi-Fi',radioHelp:'Cinco pings al router o cliente del punto de acceso. Algunos dispositivos bloquean ping. RX y TX son velocidades del enlace Wi-Fi.',
  cameraGuide:'XbotGo Chameleon · Configurar RTMP',
  cameraSteps:'Conecta el teléfono al punto de acceso de la Pi. En XbotGo, selecciona Live → Platform Streaming → RTMP. Ejemplo para court2:',
  cameraLan:'Conecta el teléfono a la misma red que la Pi. Selecciona Live → Platform Streaming → RTMP. Ejemplo para court2 en tu red local:',
  cameraUnavailable:'Esperando la dirección del Wi-Fi interno. Consulta el monitor de red.',
  cameraKey:'Contraseña / clave de transmisión',cameraFull:'URL completa para un solo campo',
  cameraVerify:'En Vídeo, comprueba que la recepción RTMP usa la misma URL completa y el modo continuo. Inicia la emisión y comprueba que aparece Grabando y que aumenta el tamaño.',
  cameraAP:'Punto de acceso para cámara',cameraOn:'Modo de acceso',apAuto:'Recuperación automática',apShared:'Wi-Fi compartido (experimental)',apDedicated:'Punto de acceso dedicado',
  cameraAPHelp:'Usa la recuperación automática para conectar o cambiar el Wi-Fi de casa. El modo compartido mantiene la conexión y usa el mismo canal. El dedicado desconecta el Wi-Fi de casa y usa Ethernet o USB para las subidas. Ambos permiten administración local y RTMP en el puerto 1935.',
  builtinLabel:'Wi-Fi interno',usbAbsent:'Conecta un adaptador Wi-Fi USB para configurar otra conexión.',shareInternet:'Permitir a los clientes del punto de acceso acceder a Internet',
  wifiLost:'Se perdió el Wi-Fi de casa. Se restauró el modo automático.',sharedFailed:'No se pudo compartir el Wi-Fi. Se restauró el modo automático. Revisa la radio, el canal y la subred.',
  usbTitle:'Wi-Fi USB',usbHelp:'Conecta la red de subida sin interrumpir la cámara. Se guarda la conexión al obtener una IP.',
  vWindows:'Carpeta compartida de Windows (SMB)',vHost:'Nombre o IP del PC',vUser:'Usuario',vPassword:'Contraseña',vShare:'Recurso/carpeta',
  vConnect:'Probar conexión',vUpload:'Probar subida',vProbeHint:'La prueba deja un archivo pequeño. No guarda cambios ni envía vídeos.',vTesting:'Probando…',vChecked:'Conexión correcta',vUploaded:'Archivo subido y verificado',
  vSession:'Grabación actual',vStorage:'Almacenamiento',vQueue:'Cola de subida',vVerified:'verificados localmente',vParts:'segmentos',
  vCheck:'Verificando',vMatch:'Partido',vUpdated:'Último informe',vLast:'Última verificación',vCamera:'Entrada de cámara',
  vPreview:'Vista previa (10 segundos)',vStopPreview:'Detener vista previa',vConnecting:'Conectando con la cámara guardada…',vLive:'Cámara guardada · 10 segundos',
  vBusyPreview:'Hay otra vista previa en curso. Inténtalo en unos segundos.',vNoPreview:'Vista previa interrumpida o no disponible. Comprueba la cámara guardada y la conexión e inténtalo de nuevo.',
  vCourt:'ID de cancha',vInput:'Conexión',vSource:'URL de cámara o recepción',
  vAndroid:'Teléfono Android por USB',vAndroidHelp:'Conecta un teléfono Android con un cable de datos, activa la depuración USB, autoriza la Pi y cierra la aplicación de cámara. Solo video.',vWebcam:'Cámara USB',vUsbNone:'Conecta una cámara UVC. Para esta entrada, el teléfono debe tener modo de cámara web USB.',vUsbMissing:'Desconectada',vUsbUpdate:'Inicia o actualiza el servicio de video para usar USB.',vUsbPick:'Selecciona una cámara',vUrlRequired:'Introduce la URL de la cámara.',
  vDelivery:'Envío de vídeo',vDeliveryHelp:'Envía el vídeo original y los datos del partido para producción remota. El modo local conserva la cola localmente. La transferencia en curso termina en su destino original.',
  vBoardName:'Nombre del marcador',vInvite:'Invitación de un solo uso',vPair:'Vincular al PC',vLocal:'Dirección local · primera opción',vExternal:'IP pública o dominio',vPort:'Puerto TCP',
  vPairHelp:'En el PC abre Connect scoreboards y crea una invitación. Pega el código aquí en una red de confianza. Tras vincular, prueba la subida y guarda. La prueba no envía grabaciones.',
  vPairUpdate:'Inicia o actualiza el servicio de vídeo en la Pi antes de activar Companion.',
  vProvider:'Almacenamiento',vExisting:'Destino rclone existente',vBucket:'Bucket y carpeta',vRemote:'Destino y carpeta',
  vKey:'Clave de cuenta de servicio (.json)',vLimit:'Límite de velocidad (512K o 1M)',vSave:'Guardar ajustes de vídeo',
  vConfirm:'¿Enviar toda la cola a este destino?',vSaved:'Ajustes guardados',vApplying:'Esperando que el grabador aplique los ajustes',
  vMissing:'Configura la cámara abajo',vInvalid:'Elige un archivo JSON de cuenta de servicio válido',vMode:'Modo guardado',vStale:'Sin datos actuales'
});
Object.assign(setupCopy.en,{
  vAll:'Receive on all Pi networks',vAllHelp:'Use only on trusted networks. Any device that can reach the RTMP port can send video. Choose the address your phone can reach below. The receiver uses its own destination.',
  vAddress:'Pi address for the camera',vPiUrl:'Full RTMP connection URL',vServer:'XbotGo server URL',
  vUse:'Use this URL',vBound:'Saved RTMP address',vGone:'Saved address unavailable',
  vSuggested:'Suggested setup for court2',vCurrent:'Saved setup for court2',
  vGuide:'Connect the camera to the same network. In XbotGo, enter the server URL and stream key separately.',
  vDraft:'Select Use this URL, then save video settings. Changing the listener restarts capture.',
  vCustom:'Custom listener saved. Keep the existing path and stream key when updating the IP.',
  vNoIp:'No Pi network address available. Check Network and try again.',
  vWifi:'Built-in Wi-Fi',vUSB:'USB Wi-Fi',vHotspot:'Camera hotspot'
});
Object.assign(setupCopy.es,{
  vAll:'Recibir en todas las redes de la Pi',vAllHelp:'Solo para redes de confianza. Cualquier dispositivo con acceso al puerto RTMP puede enviar vídeo. Elige la dirección accesible desde el teléfono. El receptor usa su propio destino.',
  vAddress:'Dirección de la Pi para la cámara',vPiUrl:'URL completa de conexión RTMP',vServer:'URL del servidor XbotGo',
  vUse:'Usar esta URL',vBound:'Dirección RTMP guardada',vGone:'Dirección guardada no disponible',
  vSuggested:'Configuración sugerida para court2',vCurrent:'Configuración guardada para court2',
  vGuide:'Conecta la cámara a la misma red. En XbotGo, introduce la URL del servidor y la clave por separado.',
  vDraft:'Selecciona Usar esta URL y guarda los ajustes de vídeo. Cambiar la dirección reinicia la captura.',
  vCustom:'Recepción personalizada. Conserva la ruta y la clave actuales al cambiar la IP.',
  vNoIp:'No hay ninguna dirección disponible. Revisa la red e inténtalo de nuevo.',
  vWifi:'Wi-Fi interno',vUSB:'Wi-Fi USB',vHotspot:'Punto de acceso'
});
let videoDirty=false,videoSaving=false,videoRequest=0,videoConfig=null;
Object.assign(uiCopy.en,{
  changePin:'Change admin PIN',currentPin:'Current PIN',newPin:'New six-digit PIN',repeatPin:'Repeat new PIN',
  pinHelp:'This changes local access to this scoreboard and signs out all browsers. Save the new PIN in your password manager on a trusted device.',
  pinMismatch:'The new PINs do not match.',pinChanged:'PIN changed. Unlock with your new PIN.',
  savedSource:'Saved camera URL',showSource:'Show full URL and credentials',hideSource:'Hide URL',
  replaceSource:'Replace URL',keepSource:'Keep saved URL',stored:'Saved',replace:'Replace',keep:'Cancel replacement',
  vCameraHelp:'Use a trusted private network. The full URL can contain a password or stream key. Changing the camera or court starts a new session.'
});
Object.assign(uiCopy.es,{
  changePin:'Cambiar PIN de administración',currentPin:'PIN actual',newPin:'Nuevo PIN de seis dígitos',repeatPin:'Repite el nuevo PIN',
  pinHelp:'Cambia el acceso local al marcador y cierra todas las sesiones. Guarda el PIN en tu gestor de contraseñas en un dispositivo de confianza.',
  pinMismatch:'Los PIN nuevos no coinciden.',pinChanged:'PIN actualizado. Entra con el nuevo PIN.',
  savedSource:'URL de cámara guardada',showSource:'Mostrar URL completa y credenciales',hideSource:'Ocultar URL',
  replaceSource:'Reemplazar URL',keepSource:'Conservar URL guardada',stored:'Guardado',replace:'Reemplazar',keep:'Cancelar cambio',
  vCameraHelp:'Usa una red privada de confianza. La URL puede contener una contraseña o clave de transmisión. Cambiar la cámara o la cancha inicia otra sesión.'
});
let editingSource=false,editingPassword=false,editingKey=false,revealTimer,sourceRequest=0;
function selectedEndpoint(){
  const kind=$('vInput').value;
  return videoConfig?.inputEndpoints?.[kind]||
    (kind===(videoConfig?.listen?'push':'pull')?videoConfig?.sourceEndpoint:'')||'';
}
function hideSource(){
  ++sourceRequest;
  clearTimeout(revealTimer);
  revealTimer=null;
  $('sourcePreview').textContent=selectedEndpoint();
  $('showSource').textContent=setupCopy[language].showSource;
}
$('showSource').onclick=async()=>{
  if(revealTimer){hideSource();return}
  const request=++sourceRequest;
  try{
    const data=await api('/api/video/source',{revision:videoConfig.revision,input:$('vInput').value});
    if(request!==sourceRequest)return;
    $('sourcePreview').textContent=data.source;
    $('showSource').textContent=setupCopy[language].hideSource;
    revealTimer=setTimeout(hideSource,30000);
  }catch(e){$('vFeedback').textContent=e.message}
};
document.addEventListener('visibilitychange',()=>{if(document.hidden)hideSource()});
window.addEventListener('hashchange',hideSource);
function resetSecrets(){
  editingSource=editingPassword=editingKey=false;
  hideSource();
}
function editSource(value){
  editingSource=true;
  $('vSource').value=value;
  renderListener();
}
$('replaceSource').onclick=()=>{
  if(editingSource){
    editingSource=false;
    $('vSource').value='';
    $('vAll').checked=listener?.ip==='0.0.0.0'&&listener?.standard;
    chosenIp='';
  }else{
    $('vAll').checked=false;
    editSource(revealTimer?$('sourcePreview').textContent:'');
  }
  hideSource();
  videoFields();
};
$('replacePassword').onclick=()=>{editingPassword=!editingPassword;$('vPassword').value='';videoFields()};
$('replaceKey').onclick=()=>{editingKey=!editingKey;$('vKey').value='';videoFields()};
let listener=null,chosenIp='';
function renderListener(){
  const c=setupCopy[language], info=listener||{}, addresses=info.addresses||[];
  const saved=addresses.find(a=>a.ip===info.ip);
  const missing=info.ip&&info.ip!=='0.0.0.0'&&!saved;
  $('vBind').hidden=!info.ip;
  $('vBind').classList.toggle('error',!!missing);
  const all=$('vAll').checked, wildcard=info.ip==='0.0.0.0';
  const savedAddress=info.ip?info.ip+':'+info.port:'';
  const savedUrl=wildcard?c.vAll+' · '+info.port:info.standard?'rtmp://'+savedAddress+'/live/court2':savedAddress;
  const savedLabel=missing?c.vGone:c.vBound;
  $('vBind').textContent=info.ip?savedLabel+' · '+savedUrl:'';
  $('vEndpoint').hidden=$('vInput').value!=='push';
  const select=$('vAddress');
  const options=addresses.map(({ip,name})=>{
    const label=ip==='192.168.4.1'&&setupState?.network?.camera?c.vHotspot:
      name===setupState?.network?.links?.usb?c.vUSB:name==='wlan0'?c.vWifi:name;
    return [ip,label+' · '+ip];
  });
  const key=JSON.stringify(options);
  if(select.dataset.list!==key){
    select.replaceChildren(...options.map(([ip,label])=>new Option(label,ip)));
    select.dataset.list=key;
  }
  if(!addresses.some(a=>a.ip===chosenIp))chosenIp='';
  const ip=chosenIp||saved?.ip||addresses[0]?.ip||'';
  select.value=ip;
  select.disabled=!ip;
  const current=(all?wildcard:ip===info.ip)&&info.standard;
  $('vSavedEndpoint').hidden=!savedUrl||!!current;
  $('vSavedLabel').textContent=savedLabel;
  $('vSavedUrl').textContent=savedUrl;
  const custom=info.ip&&!info.standard;
  $('vAll').disabled=!!custom;
  const automatic=all&&!custom&&$('vInput').value==='push';
  const usb=['usb','android'].includes($('vInput').value);
  $('vAndroidHint').hidden=$('vInput').value!=='android';
  const known=!!selectedEndpoint();
  $('savedSource').hidden=usb||!known;
  if(!revealTimer)$('sourcePreview').textContent=selectedEndpoint();
  $('replaceSource').textContent=editingSource?c.keepSource:c.replaceSource;
  $('showSource').textContent=revealTimer?c.hideSource:c.showSource;
  $('vSource').disabled=usb||automatic||(known&&!editingSource);
  $('vSource').required=!$('vSource').disabled;
  $('vSource').closest('label').hidden=$('vSource').disabled;
  const server=ip&&!custom?'rtmp://'+ip+':'+(info.port||1935)+'/live':'';
  const url=server?server+'/court2':'';
  $('vExample').hidden=!url;
  $('vAddressState').textContent=!ip?c.vNoIp:custom?c.vCustom:current?c.vCurrent:c.vSuggested;
  $('vAddressHint').textContent=url?(current?c.vGuide:all?c.vGuide+' '+(language==='es'?'Guarda los ajustes.':'Save video settings to apply.'):c.vDraft):'';
  for(const [id,value] of [['vPiUrl',url],['vServer',server]]){
    if($(id).textContent!==value)$(id).textContent=value;
  }
  $('vUse').hidden=!!current||all;
}
$('vAll').onchange=()=>{
  if(!$('vAll').checked)editSource($('vPiUrl').textContent);
  renderListener();
};
$('vAddress').onchange=()=>{
  chosenIp=$('vAddress').value;
  renderListener();
  if(!$('vAll').checked&&listener?.standard)editSource($('vPiUrl').textContent);
};
$('vUse').onclick=()=>{
  editSource($('vPiUrl').textContent);
  $('vSource').focus();
};
let pairedDevice='', recorderSupportsPairing=false;
function loadPeer(peer){
  pairedDevice=peer?.device||'';
  $('vLocal').value=peer?.local||'';
  $('vExternal').value=peer?.external||'';
  $('vPort').value=peer?.port||22822;
  $('vPairFields').hidden=!pairedDevice;
  $('vPairId').textContent=pairedDevice?'ID · '+pairedDevice.slice(-8):'';
}
function selectedPeer(){
  return {device:pairedDevice,local:$('vLocal').value.trim(),external:$('vExternal').value.trim(),port:Number($('vPort').value)};
}
$('vPair').onclick=async()=>{
  if(videoSaving||!videoConfig)return;
  const config=videoConfig, feedback=$('vFeedback'), es=language==='es';
  const code=$('vInvite').value.trim(),name=$('vBoardName').value.trim();
  if(!code||!name){feedback.textContent=es?'Introduce el nombre y el código.':'Enter a scoreboard name and invitation code.';return}
  videoSaving=true;$('vPair').disabled=true;feedback.textContent=setupCopy[language].vTesting;
  try{
    const peer=await api('/api/video',{pair:{code,name}});
    if(config!==videoConfig)return;
    $('vInvite').value='';loadPeer(peer);
    feedback.textContent=es?'Vinculado. Prueba la subida y guarda para enviar los vídeos.':'Paired. Test upload, then save to start sending queued footage.';
  }catch(e){feedback.textContent=e.message}
  finally{videoSaving=false;$('vPair').disabled=false}
};
Object.assign(uiCopy.en,{
  sessionLoading:'Loading…',
  retrying:'Reconnecting to the scoreboard…',unconfirmed:'No confirmation from the scoreboard. Check the current state before trying again.',
  cleanupTitle:'Free up recording storage',cleanupSelect:'Local segments to delete',
  cleanupHelp:'Only local Pi video is deleted. Remote copies and camera SD recordings stay intact.',
  cleanupVerified:'Verified uploads only',cleanupAll:'All (development use only)',
  cleanupRisk:'All includes unuploaded footage that may be your only copy. Includes active recordings and transfers.',cleanupActive:'plus current recording',cleanupFinal:'Delete ALL local video, including the current recording and pending uploads? This cannot be undone. Recording will briefly stop and restart if enabled. Data already sent cannot be recalled.',
  cleanupDelete:'Delete from Pi…',cleanupConfirm:'Permanently delete from the Pi?',
  cleanupRunning:'Waiting for the recorder…',cleanupStale:'The selection changed. Review the updated list and try again.',
  cleanupDone:'Deleted',cleanupSkipped:'Skipped',cleanupTimeout:'Result unavailable. Check the storage totals before retrying.'
});
Object.assign(uiCopy.es,{
  sessionLoading:'Cargando…',
  retrying:'Reconectando con el marcador…',unconfirmed:'El marcador no confirmó la operación. Revisa el estado antes de reintentar.',
  cleanupTitle:'Liberar espacio de grabación',cleanupSelect:'Segmentos locales a eliminar',
  cleanupHelp:'Solo elimina videos locales de la Pi. Se conservan las copias remotas y la SD de la cámara.',
  cleanupVerified:'Solo subidas verificadas',cleanupAll:'Todos (solo para desarrollo)',
  cleanupRisk:'Todos incluye grabaciones sin subir que podrían ser tu única copia. Incluye grabaciones y transferencias activas.',cleanupActive:'más la grabación actual',cleanupFinal:'¿Eliminar TODOS los videos locales, incluida la grabación actual y las subidas pendientes? No se puede deshacer. La grabación se interrumpirá brevemente y se reanudará si está activada. Los datos enviados se conservan.',
  cleanupDelete:'Eliminar de la Pi…',cleanupConfirm:'¿Eliminar permanentemente de la Pi?',
  cleanupRunning:'Esperando al grabador…',cleanupStale:'La selección cambió. Revisa la lista actualizada y vuelve a intentar.',
  cleanupDone:'Eliminados',cleanupSkipped:'Omitidos',cleanupTimeout:'Resultado no disponible. Revisa el espacio antes de reintentar.'
});
let cleanupPreview=null, cleanupJob=null;
function showCleanup(){
  const c=setupCopy[language], scope=$('cleanupScope').value, item=cleanupPreview?.[scope];
  $('vCleanup').hidden=!item&&!cleanupJob;
  $('cleanupSize').textContent=item?item.count+' '+c.vParts+' · '+videoSize(item.bytes)+(item.active?' · '+c.cleanupActive:''):'';
  $('cleanupWarning').hidden=scope==='verified';
  $('cleanupDelete').disabled=!(item?.count||item?.active)||!!cleanupJob;
  $('cleanupScope').disabled=!!cleanupJob;
}
$('cleanupScope').onchange=showCleanup;
$('cleanupDelete').onclick=async()=>{
  const scope=$('cleanupScope').value, item=cleanupPreview?.[scope], c=setupCopy[language];
  if(!(item?.count||item?.active)||cleanupJob)return;
  if(!confirm([c.cleanupConfirm,$('cleanupScope').selectedOptions[0].textContent,
    $('cleanupSize').textContent,scope==='verified'?c.cleanupHelp:c.cleanupRisk].join('\n')))return;
  if(scope==='all'&&!confirm(c.cleanupFinal))return;
  const job=cleanupJob={started:Date.now()};
  $('cleanupFeedback').textContent=c.cleanupRunning;
  showCleanup();
  try{
    const result=await api('/api/video/cleanup',{scope,token:item.token,confirm:true,confirmAll:scope==='all'});
    job.id=result.id;
    refreshVideo();
  }catch(e){
    if(cleanupJob!==job)return;
    cleanupJob=null;
    $('cleanupFeedback').textContent=e.message;
    showCleanup();
  }
};
let previewController;
function stopPreview(message=''){
  previewController?.abort();
  previewController=null;
  $('previewImage').hidden=true;
  $('previewImage').removeAttribute('src');
  $('previewStatus').textContent=message;
  $('vPreview').textContent=setupCopy[language].vPreview;
}
window.addEventListener('pagehide',()=>stopPreview());
$('vPreview').onclick=async()=>{
  if(previewController)return stopPreview();
  const c=setupCopy[language], controller=new AbortController(), image=$('previewImage');
  controller.signal.addEventListener('abort',()=>clearTimeout(timer));
  previewController=controller;
  $('vPreview').textContent=c.vStopPreview;
  $('previewStatus').textContent=c.vConnecting;
  let timer=setTimeout(()=>stopPreview(c.vNoPreview),15000), started=0;
  try{
    const response=await fetch('/api/video/preview',{method:'POST',cache:'no-store',signal:controller.signal,
      headers:{'Content-Type':'application/json','X-Scoreboard-Request':'1','X-Scoreboard-CSRF':csrfToken},body:'{}'});
    if(controller.signal.aborted)return;
    if(response.status===401)return lock();
    if(response.status===409)return stopPreview(c.vBusyPreview);
    if(!response.ok)throw Error();
    const reader=response.body.getReader(), decoder=new TextDecoder();
    let tail='';
    while(!controller.signal.aborted){
      const {value,done}=await reader.read();
      if(done||controller.signal.aborted)break;
      const lines=(tail+decoder.decode(value)).split('\n');
      tail=lines.pop();
      if(!lines.length)continue;
      if(!started){
        started=performance.now();
        clearTimeout(timer);
        timer=setTimeout(()=>stopPreview(),10000);
        $('previewStatus').textContent=c.vLive;
        image.hidden=false;
      }
      image.src='data:image/jpeg;base64,'+lines.pop();
    }
  }catch(error){
    // A lost stream can be restarted from the preview button.
  }finally{
    clearTimeout(timer);
    if(previewController===controller)stopPreview(started&&performance.now()-started>=9500?'':c.vNoPreview);
  }
};

function resetVideo(){
  window.reolinkPanel?.stopCamera();
  stopPreview();
  cleanupJob=cleanupPreview=usbCameras=null;
  $('cleanupFeedback').textContent='';
  $('cleanupScope').value='verified';
  showCleanup();
  loadPeer(null);recorderSupportsPairing=false;
  videoRequest++;
  videoConfig=null;
  resetSecrets();
  listener=null;chosenIp='';renderListener();
  videoDirty=false;
  $('vConfig').reset();
  $('vSave').disabled=true;
  $('videoMetrics').hidden=$('vTransfer').hidden=true;
  for(const id of ['vMatch','vUpdated','videoState','vFeedback','videoFeedback','vKeyHint','vTarget'])$(id).textContent='';
}
let usbCameras=null;
function renderUsb(c){
  const usb=$('vInput').value==='usb', select=$('vUsbDevice');
  $('vUsbField').hidden=!usb;
  if(!usb)return;

  const devices=usbCameras||[], selected=select.value||videoConfig?.usbDevice||videoConfig?.lastUsbDevice||'';
  const missing=selected&&!devices.some(d=>d.source===selected);
  const options=devices.map(d=>[d.source,d.label]);
  if(missing)options.unshift([selected,c.vUsbMissing+' · '+selected]);
  if(!selected&&devices.length!==1)options.unshift(['',c.vUsbPick]);
  const key=JSON.stringify(options);
  if(select.dataset.options!==key){
    select.replaceChildren(...options.map(([value,label])=>new Option(label,value)));
    select.dataset.options=key;
    if(selected)select.value=selected;
  }
  $('vUsbHint').textContent=!usbCameras?c.vUsbUpdate:!devices.length?c.vUsbNone:'';
}
function videoFields(){
  renderGuide();
  const c=setupCopy[language], provider=$('vProvider').value, cloud=provider==='gcs';
  const smb=provider==='smb';
  const paired=provider==='companion';
  $('vCompanion').hidden=!paired;
  $('vPairUpdate').hidden=recorderSupportsPairing;
  $('vPC').hidden=!smb;
  $('vProbeHint').hidden=paired||provider==='local';
  $('vConnect').hidden=$('vUpload').hidden=provider==='local';
  $('vKeyRow').hidden=!cloud;
  $('vLimitRow').hidden=provider==='local';
  $('vPathRow').hidden=paired||provider==='local';
  $('vPathLabel').textContent=cloud?c.vBucket:smb?c.vShare:c.vRemote;
  $('vPath').placeholder=cloud?'bucket/court-1':smb?'Recordings/court-2':'archive:folder/court-1';
  const savedPassword=videoConfig?.hasPassword&&$('vHost').value.trim()===videoConfig.smbHost&&$('vUser').value.trim()===videoConfig.smbUser;
  $('replacePassword').hidden=!savedPassword;
  $('replacePassword').textContent=c.vPassword+' · '+(editingPassword?c.keep:c.stored+' · '+c.replace);
  $('vPassword').disabled=!smb||!!(savedPassword&&!editingPassword);
  $('vPassword').required=!$('vPassword').disabled;
  $('vPassword').closest('label').hidden=$('vPassword').disabled;
  $('replaceKey').hidden=!cloud||!videoConfig?.hasKey;
  $('replaceKey').textContent=(videoConfig?.keyAccount||c.vKey)+' · '+(editingKey?c.keep:c.stored+' · '+c.replace);
  $('vKey').disabled=!cloud||!!(videoConfig?.hasKey&&!editingKey);
  $('vKey').required=!$('vKey').disabled;
  $('vKey').hidden=$('vKey').disabled;
  $('vKeyHint').textContent=videoConfig?.keyAccount||'';
  renderListener();
  renderUsb(c);
  $('vSource').placeholder=$('vInput').value==='push'?$('vPiUrl').textContent:'rtsp://192.168.10.20:554/stream1';
}
function loadVideoConfig(config,pending){
  videoConfig=config;
  resetSecrets();
  $('vConfig').reset();
  $('vBoardName').value=setupState?.identity?.name||config.court||'Y-Scores';
  loadPeer(config.receiver?.device?config.receiver:pending);
  $('vCourt').value=config.court;
  $('vAll').checked=listener?.ip==='0.0.0.0'&&listener?.standard;
  $('vInput').value=config.androidPhone?'android':config.usbDevice?'usb':config.listen?'push':'pull';
  $('vUsbDevice').replaceChildren();
  delete $('vUsbDevice').dataset.options;
  $('vProvider').value=config.provider;
  $('vHost').value=config.smbHost||'';
  $('vUser').value=config.smbUser||'';
  $('vPath').value=config.destination;
  $('vLimit').value=config.limit;
  $('vSave').disabled=false;
}
$('vProvider').onchange=()=>{
  $('vPath').value=$('vProvider').value===videoConfig?.provider?videoConfig.destination:'';
  videoFields();
};
$('vHost').oninput=$('vUser').oninput=videoFields;
$('vInput').onchange=()=>{
  hideSource();
  editingSource=false;
  $('vSource').value='';
  $('vAll').checked=$('vInput').value==='push'&&listener?.ip==='0.0.0.0'&&listener?.standard;
  videoFields();
};
$('videoMode').onchange=()=>{videoDirty=true;renderGuide()};
$('videoForm').onsubmit=event=>{event.preventDefault();refreshVideo({mode:$('videoMode').value})};
$('vConfig').onsubmit=async event=>{
  event.preventDefault();
  if(!videoConfig||videoSaving)return;
  if(!$('vSource').disabled&&!$('vSource').value.trim()){$('vSource').focus();return}
  const c=setupCopy[language], config=videoConfig;
  const settings={revision:config.revision,source:$('vSource').disabled?'':$('vSource').value.trim(),court:$('vCourt').value.trim(),
    listen:$('vInput').value==='push',provider:$('vProvider').value,destination:$('vPath').value.trim(),limit:$('vLimit').value.trim()};
  if(settings.listen&&$('vAll').checked&&!$('vAll').disabled)
    settings.source='rtmp://0.0.0.0:'+(listener?.port||1935)+'/live/court2';
  if($('vInput').value==='android'){
    settings.source='android:usb';
  }else if($('vInput').value==='usb'){
    settings.source=$('vUsbDevice').value;
    if(!usbCameras||!settings.source){
      $('vFeedback').textContent=usbCameras?c.vUsbPick:c.vUsbUpdate;return;
    }
  }else if(!settings.source&&config.inputEndpoints?.[$('vInput').value]){
    settings.restoreInput=$('vInput').value;
  }else if((config.usbDevice||config.androidPhone)&&!settings.source){
    $('vFeedback').textContent=c.vUrlRequired;return;
  }
  if(settings.provider==='smb')Object.assign(settings,{smbHost:$('vHost').value.trim(),smbUser:$('vUser').value.trim(),smbPassword:$('vPassword').disabled?'':$('vPassword').value});
  if(settings.provider==='companion')settings.receiver=selectedPeer();
  const file=$('vKey').files[0];
  if(settings.provider==='gcs'&&file){
    try{settings.key=JSON.parse(await file.text())}
    catch{$('vFeedback').textContent=c.vInvalid;return}
  }
  if(config!==videoConfig)return;
  const test=event.submitter?.value;
  if(test==='upload'||test==='connect'){
    videoSaving=true;
    const feedback=$('vFeedback');
    feedback.textContent=c.vTesting;
    try{
      const result=await api('/api/video',{test,settings});
      feedback.textContent=(test==='upload'?c.vUploaded:c.vChecked)+(result.host?' · '+result.host:'');
    }catch(error){feedback.textContent=error.message}
    finally{videoSaving=false}
    return;
  }
  if(settings.receiver&&!recorderSupportsPairing){$('vFeedback').textContent=c.vPairUpdate;return}
  if(settings.receiver&&!pairedDevice){$('vFeedback').textContent=c.vPairHelp;return}
  if(settings.provider!=='local'&&(settings.receiver&&JSON.stringify(settings.receiver)!==JSON.stringify(config.receiver)||settings.smbHost!==config.smbHost&&settings.provider==='smb'||settings.provider!==config.provider||settings.destination!==config.destination||settings.key)
     &&!confirm(c.vConfirm+' '+(settings.receiver?[settings.receiver.local,settings.receiver.external].filter(Boolean).join(' / ')+':'+settings.receiver.port:(settings.smbHost?settings.smbHost+'/':'')+settings.destination)))return;
  refreshVideo({settings});
};
function videoSize(bytes){
  return bytes>=2**30?(bytes/2**30).toFixed(2)+' GiB':(bytes/2**20).toFixed(1)+' MiB';
}
function videoTime(seconds){
  return [Math.floor(seconds/3600),Math.floor(seconds/60)%60,Math.floor(seconds)%60].map(n=>String(n).padStart(2,'0')).join(':');
}
function renderVideo(d){
  const c=setupCopy[language], live=d.online&&d.free!=null;
  cleanupPreview=live?d.cleanup:null;
  if(cleanupJob?.id&&cleanupJob.id===d.cleanupResult?.id){
    const r=d.cleanupResult;
    $('cleanupFeedback').textContent=r.stale?c.cleanupStale:
      c.cleanupDone+' '+r.removed+' · '+c.cleanupSkipped+' '+r.failed;
    $('cleanupScope').value='verified';
    cleanupJob=null;
  }else if(cleanupJob&&Date.now()-cleanupJob.started>45000){
    $('cleanupFeedback').textContent=c.cleanupTimeout;
    cleanupJob=null;
  }
  showCleanup();
  const state=d.online?d.state:'offline';
  $('videoState').textContent=state==='unconfigured'?c.vMissing:c.videoStates[state]||c.vStale;
  $('videoState').classList.toggle('warning',['offline','disk','low','waiting'].includes(state));
  $('videoMetrics').hidden=$('vTransfer').hidden=!live;
  $('vUpdated').textContent=d.at?c.vUpdated+' '+new Date(d.at*1000).toLocaleString():'';
  $('vMatch').textContent=live?[d.active?.court,d.match&&c.vMatch+' '+d.match].filter(Boolean).join(' · '):'';
  if(!live)return;
  $('vDuration').textContent=d.startedAt?videoTime(Math.max(0,d.at-d.startedAt)):'—';
  $('vBytes').textContent=videoSize(d.captured||0)+' · '+(d.segments||0)+' '+c.vParts;
  $('videoDisk').textContent=(d.free/2**30).toFixed(1)+' '+c.freeVideo+(d.systemDisk?' · microSD':'');
  $('vDiskBar').max=d.total||1;
  $('vDiskBar').value=d.total-d.free;
  $('videoQueue').textContent=d.pending+' '+c.pendingVideo;
  $('vVerified').textContent=(d.verified||0)+' '+c.vVerified;
  const phase=d.phase==='check'?c.vCheck:c.sendingVideo;
  $('vPhase').classList.toggle('warning',!!d.uploadError);
  $('vPhase').textContent=d.uploadError?(d.deliveryError||phase)+' · '+c.retryVideo+' ('+Math.max(0,Math.ceil(d.retryAt-d.at))+' s)':
    d.uploading?phase:d.remote?c.readyVideo:c.localVideo;
  const bar=$('vProgress'), details=[];
  bar.hidden=!d.uploading;
  if(d.uploading&&d.size){
    bar.max=d.size;bar.value=d.done;
    details.push(Math.min(100,Math.floor(100*d.done/d.size))+'%',videoSize(d.done)+' / '+videoSize(d.size));
  }else bar.removeAttribute('value');
  if(d.uploading&&d.speed)details.push(videoSize(d.speed)+'/s');
  if(d.uploading&&d.eta!=null)details.push('ETA '+videoTime(d.eta));
  if(d.lastVerified)details.push(c.vLast+' '+new Date(d.lastVerified*1000).toLocaleTimeString());
  $('vDetails').textContent=details.join(' · ');
  $('vTarget').textContent=[d.segment?d.target:d.active?.destination,d.segment].filter(Boolean).join(' / ');
}
let videoPoll=null;
async function refreshVideo(body){
  if(videoSaving||(!body&&videoPoll))return;
  const request=++videoRequest;
  if(!body)videoPoll=request;
  if(body)videoSaving=true;
  const feedback=$(body?.settings?'vFeedback':'videoFeedback');
  try{
    const data=await api('/api/video',body);
    if(request!==videoRequest)return;
    const c=setupCopy[language];
    if(body?.mode){videoDirty=false;feedback.textContent=c.vMode}
    if(!videoDirty)$('videoMode').value=data.mode;
    renderGuide();
    listener=data.listener;
    usbCameras=data.online&&Array.isArray(data.usbCameras)?data.usbCameras:null;
    if(body?.settings)chosenIp='';
    recorderSupportsPairing=!!(data.online&&data.companionReady);
    if(data.settings&&(!videoConfig||body?.settings))loadVideoConfig(data.settings,data.pendingReceiver);
    videoFields();
    if(body?.settings)feedback.textContent=c.vSaved;
    if(data.settings&&data.settings.revision!==data.active?.revision&&data.settings.revision)$('vFeedback').textContent=c.vApplying;
    else if($('vFeedback').textContent===c.vApplying)$('vFeedback').textContent=c.vSaved;
    renderVideo(data);
  }catch(error){
    if(request!==videoRequest)return;
    if(!body)renderVideo({online:false});
    feedback.textContent=error.message;
  }finally{
    if(body)videoSaving=false;
    if(videoPoll===request)videoPoll=null;
  }
}
setInterval(()=>{if(initialized&&activeView==='video')refreshVideo()},3000);
Object.keys(uiCopy).forEach(key=>Object.assign(setupCopy[key],uiCopy[key]));
Object.assign(setupCopy.en,{
  displayTestTitle:'Full display test',
  displayTestHelp:'Temporarily replaces the display for 60 seconds: panels 1-3, solid colors, hues, grayscale, checkerboard and moving lines. Uses saved brightness. Match clocks keep running. The current display returns automatically.',
  startDisplayTest:'Start display test',stopDisplayTest:'Stop test',
  testPhases:{panel1:'Panel 1 - left',panel2:'Panel 2 - center',panel3:'Panel 3 - right',red:'Red',green:'Green',blue:'Blue',cyan:'Cyan',magenta:'Magenta',yellow:'Yellow',white:'White',black:'Black',hues:'Hue sweep',grayscale:'Grayscale',checkerboard:'Pixel checkerboard',lines:'Moving rows and columns'}
});
Object.assign(setupCopy.es,{
  displayTestTitle:'Prueba completa de pantalla',
  displayTestHelp:'Sustituye la pantalla durante 60 segundos: paneles 1-3, colores, tonos, escala de grises, damero y movimiento. Usa el brillo guardado. Los relojes del partido siguen en marcha. La pantalla actual vuelve al terminar.',
  startDisplayTest:'Iniciar prueba',stopDisplayTest:'Detener prueba',
  testPhases:{panel1:'Panel 1 - izquierda',panel2:'Panel 2 - centro',panel3:'Panel 3 - derecha',red:'Rojo',green:'Verde',blue:'Azul',cyan:'Cian',magenta:'Magenta',yellow:'Amarillo',white:'Blanco',black:'Negro',hues:'Barrido de tonos',grayscale:'Escala de grises',checkerboard:'Damero',lines:'Filas y columnas en movimiento'}
});
setupCopy.en.modeLabels.test='Display test';setupCopy.es.modeLabels.test='Prueba de pantalla';
let displayTestBusy=false;
function renderDisplayTest(test){
  const active=test?.active===true,c=setupCopy[language];
  $('startDisplayTest').disabled=displayTestBusy||active;
  $('stopDisplayTest').hidden=!active;$('stopDisplayTest').disabled=displayTestBusy;
  $('displayTestStatus').textContent=active?(c.testPhases[test.phase]||'')+' - '+test.remaining+' s':'';
}
async function displayTestAction(action){
  displayTestBusy=true;$('startDisplayTest').disabled=true;$('stopDisplayTest').disabled=true;$('displayTestError').textContent='';
  try{renderDisplayTest(await api('/api/display-test',{action}))}catch(e){$('displayTestError').textContent=e.message}
  finally{displayTestBusy=false;await refreshStatus()}
}
$('startDisplayTest').onclick=()=>displayTestAction('start');
$('stopDisplayTest').onclick=()=>displayTestAction('stop');
setupCopy.es.updateStates={READY:'Listo',QUEUED:'En cola',DOWNLOADING:'Descargando',VERIFYING:'Verificando',WAITING_FOR_IDLE:'Esperando inactividad',STOPPING:'Deteniendo pantalla',ACTIVATING:'Activando',HEALTH_CHECK:'Comprobando pantalla',SUCCEEDED:'Instalado',ROLLING_BACK:'Restaurando versión anterior',ROLLED_BACK:'Versión anterior restaurada',FAILED:'Error de actualización',CANCELLED:'Cancelado',EXPIRED:'Caducado'};
function translateSetup(){document.documentElement.lang=language;document.querySelectorAll('[data-i18n]').forEach(el=>{el.textContent=setupCopy[language][el.dataset.i18n]??manualCopy[language][el.dataset.i18n]??el.textContent});document.querySelectorAll('[data-i18n-aria]').forEach(el=>el.setAttribute('aria-label',setupCopy[language][el.dataset.i18nAria]??manualCopy[language][el.dataset.i18nAria]??''));document.querySelectorAll('[data-i18n-alt]').forEach(el=>el.alt=setupCopy[language][el.dataset.i18nAlt]);$('language').textContent=language==='en'?'Español':'English';renderSetup();if(manualState)renderManual(manualState,manualActive)}
function renderAccess(){
  const access=setupState.access||{}, list=$('adminAddresses'); list.replaceChildren();
  const urls=access.urls?.length?access.urls:[location.origin+'/'];
  for(const address of urls){const row=document.createElement('p'),link=document.createElement('a');link.href=address;link.textContent=address;row.append(link);list.append(row)}
  if(access.hostnameUrl&&setupState.network.state!=='RECOVERY_HOTSPOT'){
    const row=document.createElement('p');row.className='hint';row.textContent=setupCopy[language].optionalHostname+': '+access.hostnameUrl;list.append(row);
  }
}
Object.assign(setupCopy.en,{
  guideTitle:'Admin guide',hotspotCredentials:'Show Wi-Fi QR and access details',scanToJoin:'Scan to join the Pi hotspot',
  homeSide:'Home',awaySide:'Away',controlTab:'Live desk',matchActions:'Match controls',correctTime:'Clock correction',
  localDisplayTitle:'Display control',resumePlatform:'Return control to Y-Sports',assignmentTitle:'Display assignment',
  platformControlHelp:'Y-Sports manages the schedule. To take local control, select a mode below and save.'
});
Object.assign(setupCopy.es,{
  guideTitle:'Guía de administración',hotspotCredentials:'Mostrar QR y datos de acceso',scanToJoin:'Escanea para conectarte a la Pi',
  homeSide:'Local',awaySide:'Visitante',controlTab:'Mesa en directo',matchActions:'Controles del partido',correctTime:'Corregir reloj',
  localDisplayTitle:'Control de pantalla',resumePlatform:'Devolver el control a Y-Sports',assignmentTitle:'Asignación de pantalla',
  platformControlHelp:'Y-Sports gestiona el horario. Para tomar el control local, selecciona un modo y guarda.'
});
const guideWidth=matchMedia('(min-width:1280px)');
$('pageGuide').open=guideWidth.matches;
guideWidth.addEventListener('change',e=>$('pageGuide').open=e.matches);

function clearHotspotCode(){
  const canvas=$('hotspotQR');
  canvas.hidden=true;canvas.width=0;
  $('hotspotDetails').textContent='';
  $('qrHint').textContent='';
}
function renderHotspotCode(){
  const n=setupState?.network;
  if(!$('hotspotAccess').open||!n?.available||!n.recoverySsid||!n.recoveryPassword){
    clearHotspotCode();return;
  }
  const es=language==='es',canvas=$('hotspotQR');
  const active=['CAMERA_HOTSPOT','SHARED_HOTSPOT','RECOVERY_HOTSPOT'].includes(n.state);
  $('qrHint').textContent=active?(es?'Escanea con la cámara del teléfono y abre la dirección indicada.':'Scan with your phone camera, then open the address below.'):
    (es?'Red apagada. Activa el punto de acceso antes de conectarte.':'Hotspot off. Start the hotspot before joining.');
  const details=[n.recoverySsid,n.recoveryPassword,n.recoveryUrl].join(' · ');
  if($('hotspotDetails').textContent===details&&!canvas.hidden)return;
  $('hotspotDetails').textContent=details;
  if(typeof WifiQR==='undefined')return;
  const escape=value=>value.replace(/[\\;,":]/g,'\\$&');
  const code=WifiQR.QrCode.encodeText('WIFI:T:WPA;S:'+escape(n.recoverySsid)+';P:'+escape(n.recoveryPassword)+';;',WifiQR.Ecc.MEDIUM);
  const scale=8;
  canvas.width=canvas.height=(code.size+8)*scale;
  const ctx=canvas.getContext('2d');
  ctx.fillStyle='white';ctx.fillRect(0,0,canvas.width,canvas.height);
  ctx.fillStyle='black';
  for(let y=0;y<code.size;y++)for(let x=0;x<code.size;x++){
    if(code.getModule(x,y))ctx.fillRect((x+4)*scale,(y+4)*scale,scale,scale);
  }
  canvas.hidden=false;
}
$('hotspotAccess').ontoggle=renderHotspotCode;
Object.assign(setupCopy.en,{
  connectionTitle:'Wi-Fi adapters',networkHelp:'Select an adapter to manage it. Switching panels keeps both connections running.',
  cameraOn:'Mode',apAuto:'Home network (no hotspot)',apShared:'Join a network + run a hotspot',apDedicated:'Hotspot only',apHardware:'Choose automatically at startup',
  oneHotspot:'Pi hotspot',openSetup:'Start temporarily for setup',
  networkTools:'Admin addresses, speed test and diagnostics',usbTitle:'USB Wi-Fi',usbHelp:'Join a network for uploads. This leaves the built-in adapter unchanged.',
  roleAuto:'Connect your phone, Pi and local receiver to the same router. The phone streams to the Pi, which sends recordings to the receiver. A setup hotspot opens only if all links fail for 90 seconds.',
  roleShared:'One radio joins Wi-Fi and hosts the hotspot on the same channel. Experimental. To change networks, select “Join a network” first.',
  roleDedicated:'This adapter only hosts the hotspot. Use USB Wi-Fi or Ethernet for internet access.',
  roleHardware:'At startup, a USB Wi-Fi adapter selects hotspot only. Without one, the Pi joins Wi-Fi and hosts the hotspot.',
  shareInternet:'Share internet with hotspot clients',radioTitle:'Connection diagnostics'
});
Object.assign(setupCopy.es,{
  connectionTitle:'Adaptadores Wi-Fi',networkHelp:'Selecciona un adaptador para configurarlo. Cambiar de panel mantiene ambas conexiones.',
  cameraOn:'Modo',apAuto:'Red local (sin punto de acceso)',apShared:'Conectarse y crear un punto de acceso',apDedicated:'Solo punto de acceso',apHardware:'Elegir al iniciar',
  oneHotspot:'Punto de acceso de la Pi',openSetup:'Activar temporalmente para configurar',
  networkTools:'Direcciones, prueba de velocidad y diagnóstico',usbTitle:'Wi-Fi USB',usbHelp:'Conecta una red para las subidas sin cambiar el Wi-Fi interno.',
  roleAuto:'Conecta el teléfono, la Pi y el receptor al mismo router. El teléfono transmite a la Pi y la Pi envía los vídeos al receptor. Si se pierden todas las conexiones durante 90 segundos, se activa la red de configuración.',
  roleShared:'La misma radio se conecta y crea un punto de acceso en el mismo canal. Experimental. Para cambiar de red, elige «Conectarse a una red».',
  roleDedicated:'Este adaptador solo crea el punto de acceso. Usa Wi-Fi USB o Ethernet para Internet.',
  roleHardware:'Al iniciar con Wi-Fi USB, la Pi solo crea el punto de acceso interno. Sin USB, también se conecta a una red.',
  shareInternet:'Compartir Internet con los clientes del punto de acceso',radioTitle:'Diagnóstico de conexiones'
});
Object.assign(setupCopy.en.networkStates,{CAMERA_HOTSPOT:'Hotspot only',SHARED_HOTSPOT:'Wi-Fi + hotspot',RECOVERY_HOTSPOT:'Setup in progress'});
Object.assign(setupCopy.es.networkStates,{CAMERA_HOTSPOT:'Solo punto de acceso',SHARED_HOTSPOT:'Wi-Fi y punto de acceso',RECOVERY_HOTSPOT:'Configuración en curso'});
let builtinEditing=false;
$('builtinChange').onclick=()=>{
  builtinEditing=!builtinEditing;
  if(!builtinEditing){$('networkForm').reset();clearWifiScan()}
  renderRadios(setupState.network);
};
let usbEditing=false, usbRadio=null, usbWasBusy=false, builtInRadio=null;
function renderCameraGuide(network){
  const c=setupCopy[language], radio=builtInRadio;
  const ip=network.effectiveMode==='shared' ? network.state==='SHARED_HOTSPOT' && '192.168.4.1' :
    (radio?.ap===!!network.camera && radio.ip)||(!network.camera&&(usbRadio?.ip||listener?.addresses?.[0]?.ip));
  $('cameraExample').hidden=!ip;
  $('cameraSteps').textContent=!ip?c.cameraUnavailable:network.camera?c.cameraSteps:c.cameraLan;
  const server=ip?'rtmp://'+ip+':1935/live':'';
  $('cameraServer').textContent=server;
  $('cameraFullUrl').textContent=server?server+'/court2':'';
}
function chooseRadio(usb){
  $('builtinPanel').hidden=usb;
  $('usbPanel').hidden=!usb;
  $('builtinChoice').setAttribute('aria-pressed',String(!usb));
  $('usbChoice').setAttribute('aria-pressed',String(usb));
  if(usb)$('hotspotAccess').open=false;
  renderGuide();
}
$('builtinChoice').onclick=()=>chooseRadio(false);
$('usbChoice').onclick=()=>chooseRadio(true);
let savingSharing=false;
$('shareInternet').onchange=async e=>{
  const enabled=e.target.checked;
  savingSharing=true;
  e.target.disabled=true;
  try{
    await setupAction('/api/network/sharing',{enabled});
  }finally{
    savingSharing=false;
    if(setupState)renderRadios(setupState.network);
  }
};
function renderSharing(n,es){
  $('sharingControls').hidden=typeof n.shareInternet!=='boolean';
  if(savingSharing)return;
  $('shareInternet').checked=!!n.shareInternet;
  $('shareInternet').disabled=$('cameraAP').disabled;
  const routes=(n.sharingUplinks||[]).join(', ');
  $('shareStatus').textContent=!n.camera?
    (es?'Solo para el modo con punto de acceso. La configuración siempre es local.':'Applies when hosting a hotspot. Temporary setup always stays local.'):
    !n.shareInternet?
    (es?'Solo acceso local.':'Local access only.'):
    routes?(es?'Conexiones disponibles: ':'Available uplinks: ')+routes:
    (es?'Esperando una conexión de salida.':'Waiting for an uplink.');
}
function connectedLabel(radio,es){
  return radio?.ssid?(es?'Conectado a ':'Connected to ')+radio.ssid:(es?'Conectado':'Connected');
}
function radioDetails(name,radio){
  return [name,radio?.ip,radio?.signal!=null?radio.signal+' dBm':''].filter(Boolean).join(' · ');
}
function renderNetworkStatus(n,c){
  $('networkStatus').textContent=c.networkStates[n.state]||n.state;
  const notice=$('networkNotice');
  if(n.state==='UNAVAILABLE'){
    const es=language==='es';
    const reason={
      missing:es?'Falta el servicio de Wi-Fi.':'The Wi-Fi service is not installed.',
      permissions:es?'Se ha denegado el acceso al servicio de Wi-Fi.':'The admin app cannot access the Wi-Fi service.',
      offline:es?'El servicio de Wi-Fi no responde.':'The Wi-Fi service is not responding.'
    }[n.reason]||(es?'No se pudo consultar el servicio de Wi-Fi.':'Could not read the Wi-Fi service status.');
    const next=setupState?.identity?.setupComplete?'':(es
      ? ' Puedes continuar con la conexión actual sin conectar un cable Ethernet.'
      : ' Select “Continue to device” to use your current connection. No Ethernet cable is required.');
    notice.hidden=false;
    notice.textContent=reason+next+(es
      ? ' Esta página se actualiza automáticamente. Si el problema persiste, pide al instalador que repare el servicio y-scores-network.'
      : ' This page retries automatically. If the problem persists, ask your installer to repair the y-scores-network service.');
    return;
  }
  const restored=n.available&&n.error==='New network was not confirmed; previous connection restored';
  notice.hidden=!n.error;
  notice.textContent=restored?(language==='es'
    ? 'El cambio anterior no se confirm\u00f3 a tiempo. Se restaur\u00f3 la red anterior. Puedes volver a intentarlo.'
    : 'The last Wi-Fi change timed out before confirmation. The previous network was restored. You can try again.'):(n.error||'');
}
function renderRadios(n){
  renderCameraGuide(n);
  const links=n.links||{}, es=language==='es';
  $('cameraAP').value=n.mode||(n.camera?'dedicated':'auto');
  for(const key of ['shared','hardware'])$('cameraAP').querySelector('[value="'+key+'"]').disabled=!n.mode;
  const c=setupCopy[language];
  const target=n.targetMode==='dedicated'?c.apDedicated:c.apShared;
  const waiting=n.targetMode==='shared'&&!n.camera&&!n.notice;
  $('apStatus').textContent=[n.mode==='hardware'&&target,c[n.notice],
    waiting&&(es?'Conecta el Wi-Fi interno para iniciar.':'Join built-in Wi-Fi to start.'),
    n.channel&&(es?'Canal ':'Channel ')+n.channel].filter(Boolean).join(' · ');
  $('retryShared').hidden=n.notice!=='sharedFailed'||n.targetMode!=='shared';
  $('retryShared').textContent=es?'Reintentar punto de acceso':'Retry hotspot';
  $('cameraAP').disabled=!!n.confirmationRequired||n.usbBusy||n.state==='CONNECTING';
  renderSharing(n,es);
  const setup=n.state==='RECOVERY_HOTSPOT';
  const live=['CAMERA_HOTSPOT','SHARED_HOTSPOT'].includes(n.state);
  const joinedWifi=!!builtInRadio?.ip&&builtInRadio.ap===false&&!setup&&
    !['CAMERA_HOTSPOT','CONNECTING','RECOVERING','DISCONNECTED'].includes(n.state);
  $('builtinConnection').hidden=!joinedWifi;
  $('builtinStatus').textContent=joinedWifi?connectedLabel(builtInRadio,es):'';
  $('builtinDetails').textContent=joinedWifi?radioDetails(builtInRadio.name,builtInRadio):'';
  $('roleHint').textContent=({auto:c.roleAuto,shared:c.roleShared,dedicated:c.roleDedicated,hardware:c.roleHardware})[$('cameraAP').value];
  $('hotspotState').textContent=setup?(es?'Activo para configuración. Solo acceso local.':'On for setup · local access only'):
    live?(es?'Activo · ':'On · ')+n.recoverySsid:(es?'Desactivado':'Off');
  $('reopenNetwork').hidden=!!n.camera||setup;
  if(n.camera||n.confirmationRequired)builtinEditing=false;
  $('builtinChange').hidden=!!n.camera||!!n.confirmationRequired||setup||waiting;
  $('builtinChange').disabled=$('cameraAP').disabled;
  $('builtinChange').textContent=builtinEditing?(es?'Cancelar':'Cancel'):joinedWifi?(es?'Cambiar red':'Change network'):(es?'Conectar a una red':'Join a network');
  $('networkForm').hidden=!!n.camera||!!n.confirmationRequired||!(setup||waiting||builtinEditing);
  $('builtinChange').setAttribute('aria-expanded',String(!$('networkForm').hidden));
  const connected=!!links.usbConnected, busy=!!n.usbBusy;
  const joined=usbWasBusy&&!busy&&!n.usbError&&connected;
  if(!links.usb||joined){
    usbEditing=false;
    resetUsbForm();
  }
  if(!connected)usbRadio=null;
  usbWasBusy=busy;
  const radio=connected&&usbRadio?.name===links.usb?usbRadio:null;
  $('usbChoice').hidden=!links.usb;
  $('builtinChoice').style.gridColumn=links.usb?'':'1 / -1';
  if(!links.usb)chooseRadio(false);
  $('usbRow').hidden=!links.usb;
  $('usbAbsent').hidden=!!links.usb;
  $('usbStatus').textContent=busy?(es?'Conectando…':'Connecting…'):connected?
    connectedLabel(radio,es):
    (es?'Sin conexión':'Disconnected');
  $('usbDetails').textContent=radioDetails(links.usb,radio);
  $('usbSummary').textContent=links.usb?[links.usb,radio?.ssid||$('usbStatus').textContent,radio?.ip].filter(Boolean).join(' · '):
    (es?'No detectado':'Not detected');
  $('builtinSummary').textContent=[builtInRadio?.name,builtInRadio?.ssid,builtInRadio?.ip,
    n.camera&&c.networkStates[n.state]].filter(Boolean).join(' · ')||c.networkStates[n.state]||'—';
  $('usbChange').hidden=!connected||busy;
  $('usbChange').textContent=usbEditing?(es?'Cancelar':'Cancel'):(es?'Cambiar red':'Change network');
  $('usbForm').hidden=busy||connected&&!usbEditing;
  $('usbChange').setAttribute('aria-expanded',String(!$('usbForm').hidden));
  document.querySelector('#usbRow [data-i18n="usbHelp"]').hidden=$('usbForm').hidden;
  $('usbConnect').disabled=n.usbBusy||!!n.confirmationRequired;
  $('usbError').textContent=n.usbError||'';

}
$('retryShared').onclick=()=>setupAction('/api/network/camera',{mode:setupState.network.mode});
$('cameraAP').onchange=async e=>{
  const n=setupState.network, mode=e.target.value;
  e.target.value=n.mode||(n.camera?'dedicated':'auto');
  const prompt=language==='es'?'El Wi-Fi cambiará. Guarda los datos de acceso antes de continuar.':'Wi-Fi will change. Save the hotspot details before continuing.';
  if((mode==='shared'&&!n.camera)||confirm(prompt+' '+n.recoverySsid+' → '+n.recoveryUrl))await setupAction('/api/network/camera',n.mode?{mode}:{enabled:mode==='dedicated'});
};
function wifiScanner(buttonId,inputId,passwordId,hiddenId,url){
  const button=$(buttonId),message=document.createElement('p'),results=document.createElement('div');
  message.className='hint';
  message.setAttribute('role','status');
  results.className='wifi-results';
  (button.closest('.actions')||button).after(message,results);
  let generation=0;
  button.onclick=async()=>{
    const id=++generation,es=language==='es';
    button.disabled=true;
    results.replaceChildren();
    message.textContent=es?'Buscando redes…':'Scanning for networks…';
    try{
      const {ssids}=await api(url);
      if(id!==generation)return;
      message.textContent=ssids.length?
        (es?'Selecciona una red':'Choose a network')+' ('+ssids.length+')':
        (es?'No se encontraron redes. Introduce el nombre manualmente.':'No networks found. Enter the network name manually.');
      for(const ssid of ssids){
        const item=document.createElement('button');
        item.type='button';
        item.className='secondary';
        item.textContent=ssid;
        item.onclick=()=>{
          if($(inputId).value!==ssid)$(passwordId).value='';
          $(inputId).value=ssid;
          $(hiddenId).checked=false;
          clear();
          $(passwordId).focus();
        };
        results.append(item);
      }
    }catch(e){
      if(id===generation)message.textContent=(es?'Error al buscar redes: ':'Scan failed: ')+e.message;
    }finally{if(id===generation)button.disabled=false}
  };
  function clear(){
    generation++;
    results.replaceChildren();
    message.textContent='';
    button.disabled=false;
  }
  return clear;
}
const clearUsbScan=wifiScanner('usbScan','usbSSID','usbPassword','usbHidden','/api/network/scan-usb');
function resetUsbForm(){
  $('usbForm').reset();
  clearUsbScan();
}
$('usbChange').onclick=()=>{
  usbEditing=!usbEditing;
  if(!usbEditing)resetUsbForm();
  renderRadios(setupState.network);
};
$('usbForm').onsubmit=async e=>{
  e.preventDefault();
  const password=$('usbPassword').value;
  $('usbPassword').value='';
  await setupAction('/api/network/usb',{ssid:$('usbSSID').value,password,hidden:$('usbHidden').checked});
};
function renderSetup(){if(!setupState)return;const {identity:i,platform:p,network:n}=setupState,c=setupCopy[language];$('setupHeading').textContent=i.setupComplete?c.setupEyebrow:c.wizard;$('setupIntro').textContent=i.setupComplete?c.existingIntro:c.newIntro;renderNavigation();renderAccess();$('finishSetup').hidden=i.setupComplete;$('finishSetup').disabled=!i.locked;$('deviceId').readOnly=i.locked;if(document.activeElement!==$('deviceName')&&!$('deviceName').dataset.dirty)$('deviceName').value=i.name;if(document.activeElement!==$('deviceId'))$('deviceId').value=i.id;$('platformEnabled').checked=i.platformEnabled;$('generatePin').disabled=!i.locked||!!p.status?.owner||!!p.recoveryRequired;$('credentialRecovery').hidden=!p.recoveryRequired;$('recoverCredential').disabled=recoveryBusy;$('cancelPin').hidden=!p.claim;$('pairingDetails').hidden=!p.claim;if(p.claim){$('pairingPin').textContent=p.claim.pairingPin.slice(0,4)+' '+p.claim.pairingPin.slice(4);$('pairingExpiry').textContent=c.expiry+new Date(p.claim.expiresAt).toLocaleString(language)}else{$('pairingPin').textContent='';$('pairingExpiry').textContent=''}$('platformStatus').textContent=(p.status?.owner?c.linked+(p.status.owner.displayName||p.status.owner.subject):c.unpaired)+(p.error?' · '+p.error:'');renderNetworkStatus(n,c);$('networkControls').hidden=!n.available;renderRadios(n);$('confirmNetwork').hidden=!n.confirmationRequired;$('reopenNetwork').disabled=!!n.confirmationRequired;renderHotspotCode()}
async function refreshSetup(){if(setupPolling)return;setupPolling=true;try{setupState=await api('/api/setup');renderSetup();if(activeView==='manual')await refreshRoster()}catch(e){$('setupFeedback').textContent=e.message}finally{setupPolling=false}}
async function setupAction(path,value){delete $('setupFeedback').dataset.i18n;$('setupFeedback').textContent='…';try{await api(path,value);$('setupFeedback').dataset.i18n='saved';$('setupFeedback').textContent=setupCopy[language].saved;await refreshSetup();return true}catch(e){$('setupFeedback').textContent=e.message;return false}}
$('language').onclick=()=>{language=language==='en'?'es':'en';localStorage.setItem('yscores-language',language);translateSetup()};
$('deviceName').oninput=()=>{$('deviceName').dataset.dirty='1'};
$('identityForm').onsubmit=async e=>{e.preventDefault();if(await setupAction('/api/identity',{name:$('deviceName').value,id:$('deviceId').value}))delete $('deviceName').dataset.dirty};
$('finishSetup').onclick=async()=>{if(await setupAction('/api/setup/complete',{}))renderNavigation('display',true)};
$('generatePin').onclick=()=>setupAction('/api/platform/claim',{});
$('credentialRecoveryForm').onsubmit=async e=>{e.preventDefault();if(recoveryBusy)return;recoveryBusy=true;const recoveryPin=$('recoveryCode').value.replace(/\s/g,'');$('recoveryCode').value='';$('recoverCredential').disabled=true;try{await setupAction('/api/platform/recover',{recoveryPin});await refreshStatus()}finally{recoveryBusy=false;$('recoverCredential').disabled=false}};
$('cancelPin').onclick=()=>setupAction('/api/platform/cancel',{});
$('platformEnabled').onchange=()=>setupAction('/api/platform/enabled',{enabled:$('platformEnabled').checked});
const clearWifiScan=wifiScanner('scan','ssid','wifiPassword','hiddenSsid','/api/network/scan');
$('networkForm').onsubmit=async e=>{e.preventDefault();const password=$('wifiPassword').value;$('wifiPassword').value='';await setupAction('/api/network/connect',{ssid:$('ssid').value,password,hidden:$('hiddenSsid').checked})};
$('confirmNetwork').onclick=()=>setupAction('/api/network/confirm',{});
$('reopenNetwork').onclick=()=>{
  const n=setupState.network;
  if(confirm((language==='es'?'La conexión se interrumpirá. Conéctate a ':'Wi-Fi will disconnect. Save the hotspot password first. Join ')+n.recoverySsid+' → '+n.recoveryUrl))setupAction('/api/network/reopen',{});
};

const manualCopy={
en:{manualMode:'Manual',manualModeHint:'Local handball controls',platformGate:'Y-Sports matches require pairing and a healthy account connection. Manual controls work locally.',localOnly:'On this device',manualTitle:'Manual scoreboard',offlineReady:'Works without an account',manualHelp:'Apply Manual to the display, then control the match here. Handball timeouts belong to a team; penalties belong to numbered players.',controlTab:'Match controls',basicTab:'Basic setup',sport:'Sport',handball:'Handball',teamA:'Team A name',teamB:'Team B name',periodMinutes:'Minutes per period',periodCount:'Number of periods',clockDirection:'Clock direction',countUp:'Count up',countDown:'Count down',timeoutLimit:'Timeouts per team, per match',timeoutDuration:'Timeout duration (seconds)',penaltyDuration:'Penalty duration (seconds)',saveManualSetup:'Save basic setup',elapsedCorrection:'Correct elapsed time in this period (mm:ss)',adjustClock:'Set clock',resetManual:'Reset match · keep setup',restartHelp:'Pause before changing setup or periods. A restart pauses the match at the last checkpoint (up to five seconds earlier). Penalties carry across periods; the clock stays paused after timeouts.',startClock:'Start clock',pauseClock:'Pause',nextPeriod:'Next period',endTimeout:'End timeout',period:'Period',running:'Clock running',paused:'Clock paused',periodEnded:'Period ended',timeout:'Timeout',remaining:'remaining',used:'used',playerNumber:'Player number',addPenalty:'Add penalty',removePenalty:'Remove penalty',callTimeout:'Call team timeout',restoreTimeout:'Undo timeout count',noPenalties:'No active penalties',inactive:'Apply Manual to the display to enable match controls.',resetQuestion:'Reset goals, penalties, timeouts and the clock for a new match?',saved:'Saved on this device.',invalidClock:'Enter elapsed time as mm:ss.',goalMinus:'Remove goal',goalPlus:'Add goal'},
es:{manualMode:'Manual',manualModeHint:'Controles locales de balonmano',platformGate:'Los partidos de Y-Sports requieren vinculación y una conexión de cuenta activa. Los controles manuales funcionan localmente.',localOnly:'En este dispositivo',manualTitle:'Marcador manual',offlineReady:'Funciona sin cuenta',manualHelp:'Aplica Manual a la pantalla y controla el partido aquí. Los tiempos muertos pertenecen a un equipo; las sanciones, a jugadores con número.',controlTab:'Controles del partido',basicTab:'Configuración básica',sport:'Deporte',handball:'Balonmano',teamA:'Nombre del equipo A',teamB:'Nombre del equipo B',periodMinutes:'Minutos por periodo',periodCount:'Número de periodos',clockDirection:'Dirección del reloj',countUp:'Ascendente',countDown:'Descendente',timeoutLimit:'Tiempos muertos por equipo y partido',timeoutDuration:'Duración del tiempo muerto (segundos)',penaltyDuration:'Duración de la sanción (segundos)',saveManualSetup:'Guardar configuración básica',elapsedCorrection:'Corregir tiempo transcurrido del periodo (mm:ss)',adjustClock:'Ajustar reloj',resetManual:'Reiniciar partido · conservar ajustes',restartHelp:'Pausa antes de cambiar ajustes o periodos. Un reinicio pausa el partido en el último punto guardado (hasta cinco segundos antes). Las sanciones continúan entre periodos; el reloj queda pausado tras un tiempo muerto.',startClock:'Iniciar reloj',pauseClock:'Pausar',nextPeriod:'Siguiente periodo',endTimeout:'Finalizar tiempo muerto',period:'Periodo',running:'Reloj en marcha',paused:'Reloj pausado',periodEnded:'Periodo terminado',timeout:'Tiempo muerto',remaining:'restantes',used:'usados',playerNumber:'Número del jugador',addPenalty:'Añadir sanción',removePenalty:'Eliminar sanción',callTimeout:'Pedir tiempo muerto',restoreTimeout:'Corregir conteo de tiempos muertos',noPenalties:'Sin sanciones activas',inactive:'Aplica Manual a la pantalla para activar los controles del partido.',resetQuestion:'¿Reiniciar goles, sanciones, tiempos muertos y reloj para un nuevo partido?',saved:'Guardado en este dispositivo.',invalidClock:'Introduce el tiempo transcurrido como mm:ss.',goalMinus:'Quitar gol',goalPlus:'Añadir gol'}
};
function updatePlatformGate(available){const changed=available&&!platformAvailable;platformAvailable=available;$('platformGate').hidden=available;return changed}
function manualTab(setup){$('manualSetup').hidden=!setup;$('manualControl').hidden=setup;$('basicTab').setAttribute('aria-selected',String(setup));$('controlTab').setAttribute('aria-selected',String(!setup));$('basicTab').tabIndex=setup?0:-1;$('controlTab').tabIndex=setup?-1:0}
const formatClock=s=>`${String(Math.floor(s/60)).padStart(2,'0')}:${String(s%60).padStart(2,'0')}`;
function manualButton(label,action,extra={}){const button=document.createElement('button');button.type='button';button.className='secondary';button.textContent=label;button.dataset.manual='1';button.onclick=()=>manualCommand(action,extra);return button}
let teamLanguage='',penaltySignatures=['',''];
function buildManualTeams(){const c=manualCopy[language];const oldNumbers=[0,1].map(i=>$('playerNumber'+i)?.value||'');$('manualTeams').replaceChildren();penaltySignatures=['',''];for(let i=0;i<2;i++){const card=document.createElement('section');card.className='manual-team';const name=document.createElement('h3');name.id='manualName'+i;card.append(name);
const picker=document.createElement('select');
picker.className='protocol-player';picker.id='scorer'+i;picker.hidden=true;picker.dataset.manual='1';
picker.onchange=()=>{const number=$('playerNumber'+i);number.value=picker.selectedOptions[0]?.dataset.number||'';number.required=!picker.value};
card.append(picker);rosterKey='';
const row=document.createElement('div');row.className='row score-row';const minus=manualButton('−','goal',{team:i,delta:-1});minus.id='minusGoal'+i;minus.setAttribute('aria-label',c.goalMinus+' '+(i?'B':'A'));const plus=manualButton('+','goal',{team:i,delta:1});plus.setAttribute('aria-label',c.goalPlus+' '+(i?'B':'A'));plus.className='primary';plus.textContent='+ '+c.goalPlus;minus.textContent='−1';row.append(plus,minus);card.append(row);const timeouts=document.createElement('p');timeouts.id='manualTimeouts'+i;timeouts.className='hint';card.append(timeouts);const timeoutRow=document.createElement('div');timeoutRow.className='row';const call=manualButton(c.callTimeout,'timeout',{team:i});call.id='callTimeout'+i;const restore=manualButton(c.restoreTimeout,'restoreTimeout',{team:i});restore.id='restoreTimeout'+i;timeoutRow.append(call,restore);card.append(timeoutRow);const label=document.createElement('label');label.htmlFor='playerNumber'+i;label.textContent=c.playerNumber;card.append(label);const entry=document.createElement('form');entry.className='penalty-entry';const number=document.createElement('input');number.id='playerNumber'+i;number.type='number';number.min='0';number.max='999';number.required=true;number.oninput=()=>{picker.value='';number.required=true};number.value=oldNumbers[i];const add=document.createElement('button');add.type='submit';add.className='secondary';add.textContent=c.addPenalty;add.dataset.manual='1';entry.append(number,add);entry.onsubmit=e=>{e.preventDefault();manualCommand('penalty',{team:i,number:Number(number.value)})};card.append(entry);
    for(const control of [timeouts,timeoutRow,label,entry])control.classList.add('standard-control');
    const teamPenalty=manualButton('+ 2 min','teamPenalty',{team:i});
    teamPenalty.classList.add('friendly-penalty');card.append(teamPenalty);
    const list=document.createElement('div');list.id='manualPenalties'+i;card.append(list);$('manualTeams').append(card)}teamLanguage=language}
function renderManual(state,active){if(!state||(manualState&&state.revision<manualState.revision))return;$('finishAssigned').hidden=!state.platformMatchId||state.finished;
$('finishAssigned').disabled=!active||manualBusy||state.running||!!state.timeout;
$('deskName0').textContent=state.settings.teamA;
$('deskName1').textContent=state.settings.teamB;
$('startClock').hidden=state.running||!!state.timeout;
$('pauseClock').hidden=!state.running;
manualState=state;manualActive=active;const c=manualCopy[language],config=state.settings;if(teamLanguage!==language)buildManualTeams();$('manualClock').textContent=formatClock(state.clockSeconds);$('manualPeriod').textContent=`${c.period} ${state.period} / ${config.periods}`;$('manualClockStatus').textContent=!active?c.inactive:state.timeout?`${c.timeout} · ${config[state.timeout.team?'teamB':'teamA']} · ${state.timeoutRemaining}s`:state.running?c.running:state.elapsed>=config.periodSeconds?c.periodEnded:c.paused;renderProtocol();const disabled=manualBusy||!active||state.finished===true;document.querySelectorAll('[data-manual]').forEach(b=>b.disabled=disabled);$('startClock').disabled=disabled||state.running||!!state.timeout||state.elapsed>=config.periodSeconds;$('pauseClock').disabled=disabled||!state.running;$('nextPeriod').disabled=disabled||state.running||!!state.timeout||state.period>=config.periods;$('endTimeout').hidden=!state.timeout;$('endTimeout').disabled=disabled;$('adjustClock').disabled=disabled||state.running||!!state.timeout;$('resetClock').disabled=disabled||state.running||!!state.timeout;$('elapsedCorrection').disabled=disabled||state.running||!!state.timeout;if(!clockEditorDirty&&document.activeElement!==$('elapsedCorrection'))$('elapsedCorrection').value=formatClock(state.clockSeconds);$('resetManual').disabled=manualBusy||state.running||!!state.timeout||!!state.platformMatchId&&!state.finished;$('saveManualSetup').disabled=!!state.finished||manualBusy||state.running||!!state.timeout;for(let i=0;i<2;i++){const team=state.teams[i];$('manualName'+i).textContent=config[i?'teamB':'teamA'];$('manualScore'+i).textContent=team.score;$('minusGoal'+i).disabled=disabled||team.score===0;$('manualTimeouts'+i).textContent=`${c.timeout}: ${team.timeoutsRemaining} ${c.remaining} · ${team.timeoutsUsed} ${c.used}`;$('callTimeout'+i).disabled=disabled||!!state.timeout||team.timeoutsRemaining===0||state.elapsed>=config.periodSeconds;$('restoreTimeout'+i).disabled=disabled||team.timeoutsUsed===0;const signature=JSON.stringify(team.penalties.map(p=>[p.id,p.number]));if(signature!==penaltySignatures[i]){const list=$('manualPenalties'+i);list.replaceChildren();if(!team.penalties.length){const hint=document.createElement('p');hint.className='hint';hint.textContent=c.noPenalties;list.append(hint)}team.penalties.forEach(p=>{const row=document.createElement('div');row.className='penalty-row';const label=document.createElement('span');label.id='penalty-'+p.id;const remove=manualButton('×','removePenalty',{team:i,id:p.id});remove.setAttribute('aria-label',`${c.removePenalty} ${p.number==null?'2 min':'#'+p.number}`);remove.disabled=disabled;row.append(label,remove);list.append(row)});penaltySignatures[i]=signature}team.penalties.forEach(p=>{$('penalty-'+p.id).textContent=`${p.number==null?'2 min':'#'+p.number} · ${formatClock(p.remainingSeconds)}`})}if(!manualSetupDirty){$('manualSport').value=config.sport;$('manualTeamA').value=config.teamA;$('manualTeamB').value=config.teamB;$('periodMinutes').value=config.periodSeconds/60;$('periodCount').value=config.periods;$('clockDirection').value=config.clockDirection;$('timeoutLimit').value=config.timeoutLimit;$('timeoutDuration').value=config.timeoutSeconds;$('penaltyDuration').value=config.penaltySeconds}}
async function manualCommand(action,extra={}){
  if(manualBusy||!manualState)return;
  const picker=$('scorer'+extra.team);
  const credit=picker&&!picker.hidden&&(action==='penalty'||(action==='goal'&&extra.delta===1));
  if(credit&&picker.value)extra={...extra,playerId:picker.value};
  manualBusy=true;renderManual(manualState,manualActive);
  $('manualFeedback').textContent='…';$('protocolError').textContent='';
  try{
    const state=await api('/api/manual',{action,revision:manualState.revision,...extra});
    if(credit&&extra.playerId){picker.value='';picker.onchange()}
    if(action==='setup'||action==='startPrepared')manualSetupDirty=false;
    if(['setClock','reset','adjustClock','startPrepared'].includes(action))clockEditorDirty=false;
    if(action==='startPrepared'){manualTab(false);modeDirty=false}
    renderManual(state,manualActive);$('manualFeedback').textContent=manualCopy[language].saved;
    await refreshStatus();
  }catch(e){
    $('manualFeedback').textContent=e.message;
    if(action==='startPrepared')$('protocolError').textContent=e.message;
    await refreshStatus();
  }finally{manualBusy=false;renderManual(manualState,manualActive)}
}
$('finishAssigned').onclick=()=>{
  if(confirm(setupCopy[language].finishConfirm))manualCommand('finish');
};
let rosterRequest=0,prepared=null,expectsRoster=false,rosterKey='';
const protocolText=(en,es)=>language==='es'?es:en;
function renderProtocol(){
  const state=manualState,r=prepared,t=protocolText,button=$('protocolStart');
  const linked=!!r&&r.matchId===state.platformMatchId;
  const resume=linked&&!manualActive&&!state.finished;
  const blocked=!!state.platformMatchId&&!linked&&!state.finished;
  $('protocolCard').hidden=!r&&!expectsRoster;
  $('manualInactive').hidden=manualActive||!!r?.canUpload&&!blocked;
  $('preparedRoster').hidden=!r;
  button.hidden=!r||(linked?!resume:!r.canUpload||blocked);
  button.disabled=manualBusy||(!resume&&(state.running||!!state.timeout));
  button.textContent=resume?t('Resume protocol','Reanudar acta'):t('Start match protocol','Iniciar acta');
  $('protocolTitle').textContent='Y-Sports · '+(r?r.teams.map(team=>team.name+' ('+team.players.length+')').join(' vs '):t('Assigned match','Partido asignado'));
  $('protocolHint').textContent=!r?t('Waiting for the roster. Check the Y-Sports connection.','Esperando la plantilla. Revisa la conexión con Y-Sports.'):
    blocked?t('Finish the current recording first.','Primero finaliza el registro actual.'):
    linked&&state.finished?t('Finished. Check upload progress in local match history.','Finalizado. Revisa el envío en el historial local.'):
    resume?t('Resume local control without resetting the score.','Recupera el control local sin reiniciar el marcador.'):
    linked?t('Recording this match. Select a player before adding a goal or penalty.','Acta activa. Elige un jugador antes de añadir un gol o una sanción.'):
    !r.canUpload?t('Read only. Enable protocol upload for this device in Y-Sports.','Solo lectura. Activa el envío del acta en Y-Sports.'):
    button.disabled&&!manualBusy?t('Pause the clock and end any timeout first.','Pausa el reloj y termina el tiempo muerto.'):
    t('Ready to record and upload to Y-Sports. The clock starts paused.','Listo para registrar y enviar a Y-Sports. El reloj comienza en pausa.');
  const key=JSON.stringify([language,linked,r?.matchId,r?.teams]);
  if(key===rosterKey)return;
  rosterKey=key;
  const contents=$('rosterContents');contents.replaceChildren();
  for(let i=0;i<2;i++){
    const picker=$('scorer'+i),team=r?.teams[i];
    if(picker.value){picker.value='';picker.onchange()}
    picker.replaceChildren();picker.hidden=!linked||!team.players.length;
    if(!team)continue;
    const heading=document.createElement('h3'),list=document.createElement('ul');
    heading.textContent=team.name;contents.append(heading,list);
    picker.setAttribute('aria-label',t('Player','Jugador')+' · '+team.name);
    picker.add(new Option(t('Select player (optional)','Elegir jugador (opcional)'),''));
    team.players.forEach((p,index)=>{
      const label=[p.playerNumber==null?'':'#'+p.playerNumber,p.displayName].filter(Boolean).join(' · ')||t('Player ','Jugador ')+(index+1);
      const item=document.createElement('li');item.textContent=label;list.append(item);
      if(linked){const option=new Option(label,p.id);option.dataset.number=p.playerNumber??'';picker.add(option)}
    });
  }
}
$('protocolStart').onclick=async()=>{
  if(!prepared||manualBusy||!manualState)return;
  const t=protocolText;
  if(manualState.platformMatchId!==prepared.matchId){
    if(confirm(t('Archive the current local game and take display control? This opens a new protocol at 0–0 with the clock paused. Events and the final result will upload to Y-Sports.','¿Archivar el partido local y tomar el control? Se abrirá un acta a 0–0 con el reloj en pausa. Los eventos y el resultado se enviarán a Y-Sports.')))
      await manualCommand('startPrepared',{matchId:prepared.matchId,takeControl:true});
  }else if(confirm(t('Take local display control and resume this protocol?','¿Tomar el control local y reanudar el acta?'))){
    manualBusy=true;
    try{await api('/api/config',{mode:'manual'});modeDirty=false;manualTab(false);await refreshStatus()}
    catch(e){$('protocolError').textContent=e.message}
    finally{manualBusy=false;renderManual(manualState,manualActive)}
  }
};
async function refreshRoster(){
  if(!initialized)return;
  const request=++rosterRequest;
  try{
    const {roster}=await api('/api/prepared-roster');
    if(request!==rosterRequest||!initialized)return;
    prepared=roster;
    if(manualState)renderManual(manualState,manualActive);
  }catch(error){if(request===rosterRequest)$('protocolError').textContent=error.message}
}
let historyPage=null,historyRequest=0;
async function loadGameHistory(before=null){
  const request=++historyRequest;
  $('moreGames').hidden=true;
  $('historyStatus').textContent='';
  if(before===null)$('gameHistoryList').replaceChildren();
  try{
    const page=await api('/api/manual/games'+(before===null?'':'?before='+before));
    if(request!==historyRequest||!initialized)return;
    for(const game of page.games){
      const item=document.createElement('li');
      const [a,b]=game.teams;
      const date=new Date(game.startedAt.replace(' ','T')+'Z').toLocaleString(language);
      const link=document.createElement('a');
      link.href='/api/manual/games/'+encodeURIComponent(game.id);
      link.target='_blank';link.rel='noopener';
      link.textContent=setupCopy[language].journal;
      item.append(date+' '+(game.active?'('+setupCopy[language].currentGame+') ':'')+
                  a.name+' '+a.score+' - '+b.score+' '+b.name+' ',link);
      if(game.upload)item.append(' '+setupCopy[language].uploadProgress+' '+game.upload.acknowledged+'/'+game.upload.total+' '+game.upload.error);
      $('gameHistoryList').append(item);
    }
    historyPage=page.nextBefore;
    $('moreGames').hidden=historyPage===null;
  }catch(error){if(request===historyRequest)$('historyStatus').textContent=error.message}
}
$('gameHistory').ontoggle=()=>{
  if($('gameHistory').open)loadGameHistory();
  else historyRequest++;
};
$('moreGames').onclick=()=>loadGameHistory(historyPage);
const friendlyDesk=$('friendlyDesk');
friendlyDesk.checked=localStorage.getItem('yscores-friendly')==='true';
$('manualPanel').classList.toggle('friendly',friendlyDesk.checked);
friendlyDesk.onchange=()=>{
  localStorage.setItem('yscores-friendly',String(friendlyDesk.checked));
  $('manualPanel').classList.toggle('friendly',friendlyDesk.checked);
};
$('showOverlay').onclick=async()=>{
  try{
    const link=await api('/api/overlay-link');
    if(!initialized)return;
    const field=$('overlayUrl');
    field.value=new URL(link.path,location.origin).href;
    field.hidden=false;field.select();
  }catch(error){$('manualFeedback').textContent=error.message}
};
$('controlTab').onclick=()=>manualTab(false);$('basicTab').onclick=()=>manualTab(true);
[$('controlTab'),$('basicTab')].forEach(tab=>tab.onkeydown=e=>{
  if(['ArrowLeft','ArrowRight','Home','End'].includes(e.key)){e.preventDefault();const setup=e.key==='End'||(e.key!=='Home'&&tab.id==='controlTab');manualTab(setup);$(setup?'basicTab':'controlTab').focus()}
});
$('startClock').onclick=()=>manualCommand('start');$('pauseClock').onclick=()=>manualCommand('pause');$('nextPeriod').onclick=()=>manualCommand('nextPeriod');$('endTimeout').onclick=()=>manualCommand('endTimeout');
$('manualSetupForm').oninput=()=>{manualSetupDirty=true};$('manualSetupForm').onchange=()=>{manualSetupDirty=true};
$('manualSetupForm').onsubmit=e=>{e.preventDefault();manualCommand('setup',{settings:{sport:$('manualSport').value,teamA:$('manualTeamA').value,teamB:$('manualTeamB').value,periodSeconds:Math.round(Number($('periodMinutes').value)*60),periods:Number($('periodCount').value),clockDirection:$('clockDirection').value,timeoutLimit:Number($('timeoutLimit').value),timeoutSeconds:Number($('timeoutDuration').value),penaltySeconds:Number($('penaltyDuration').value)}})};
$('adjustClock').onclick=()=>{const value=$('elapsedCorrection').value;if(!/^\d{1,3}:[0-5]\d$/.test(value)){$('manualFeedback').textContent=setupCopy[language].invalidClock;return}const [minutes,seconds]=value.split(':').map(Number);const displaySeconds=minutes*60+seconds;if(displaySeconds>manualState.settings.periodSeconds){$('manualFeedback').textContent=setupCopy[language].clockRange+formatClock(manualState.settings.periodSeconds);return}manualCommand('setClock',{seconds:displaySeconds})};
$('elapsedCorrection').oninput=()=>{clockEditorDirty=true};
$('elapsedCorrection').onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();if(!$('adjustClock').disabled)$('adjustClock').click()}};
let pendingReset=null;
function confirmLocalReset(clockOnly){
  pendingReset=clockOnly?'clock':'match';
  $('resetTitle').textContent=setupCopy[language][clockOnly?'resetClock':'resetMatchTitle'];
  $('resetDescription').textContent=setupCopy[language][clockOnly?'resetClockQuestion':'resetQuestion'];
  $('resetDialog').showModal();
}
$('resetClock').onclick=()=>confirmLocalReset(true);
$('resetManual').onclick=()=>confirmLocalReset(false);
$('cancelReset').onclick=()=>{$('resetDialog').close();pendingReset=null};
$('resetDialog').oncancel=()=>{pendingReset=null};
$('confirmReset').onclick=()=>{
  const action=pendingReset;pendingReset=null;$('resetDialog').close();
  if(action==='clock')manualCommand('adjustClock',{seconds:0});else if(action==='match')manualCommand('reset');
};
manualTab(false);translateSetup();
refreshStatus().finally(()=>{$('sessionLoading').hidden=true});
setInterval(()=>{if(initialized)refreshStatus()},750);setInterval(()=>{if(initialized)refreshSetup()},5000);

$('resumePlatform').onclick=async()=>{
  if(resuming||!platformAvailable)return;
  if(manualActive&&manualState?.running&&!confirm(language==='es'?'¿Pausar el reloj y devolver el control a Y-Sports?':'Pause the clock and return control to Y-Sports?'))return;
  resuming=true;$('resumePlatform').disabled=true;
  try{
    await api('/api/platform/resume',{});
    modeDirty=false;chooseMode('');$('feedback').textContent='';delete $('feedback').dataset.i18n;
    await refreshStatus();
  }catch(e){$('runtimeError').textContent=e.message}
  finally{resuming=false}
};

async function deferUpdates(minutes){try{await api('/api/updates/defer',{minutes});$('updateFeedback').textContent=setupCopy[language].saved;await refreshStatus()}catch(e){$('updateFeedback').textContent=e.message}}
$('deferHour').onclick=()=>deferUpdates(60);$('deferDay').onclick=()=>deferUpdates(1440);$('resumeUpdates').onclick=()=>deferUpdates(0);

let checkingRadios=false, testingSpeed=false;
function radioCard(r){
  const es=language==='es',card=document.createElement('article');
  const title=document.createElement('h3'),description=document.createElement('p'),list=document.createElement('dl');
  title.textContent=(r.usb?'USB Wi-Fi':es?'Wi-Fi interno':'Built-in Wi-Fi')+' · '+r.name;
  description.textContent=[r.ssid,r.ip,r.ap?r.clients+(es?' clientes':' clients'):''].filter(Boolean).join(' · ')||(es?'Sin conexión':'Disconnected');
  const metric=(label,value,unit='')=>{
    const term=document.createElement('dt'),data=document.createElement('dd');
    term.textContent=label;data.textContent=value==null?'—':value+unit;
    list.append(term,data);
  };
  metric(es?'Señal':'Signal',r.signal,' dBm');
  metric('RX / TX',(r.rx??'—')+' / '+(r.tx??'—'),' Mbps');
  metric(es?'Destino':'Ping target',r.target);
  metric(es?'Latencia media':'Avg. latency',r.ms,' ms');
  metric(es?'Variación':'Jitter',r.jitter,' ms');
  metric(es?'Paquetes perdidos':'Packet loss',r.loss,'%');
  card.append(title,description,list);
  return card;
}
async function refreshRadios(){
  if(!initialized||activeView!=='network'||checkingRadios||document.hidden)return;
  checkingRadios=true;
  const select=$('speedLink'),es=language==='es';
  try{
    const stats=await api('/api/network/monitor');
    if(!initialized)return;
    usbRadio=stats.radios.find(r=>r.usb);
    builtInRadio=stats.radios.find(r=>!r.usb&&r.name!=='ysap0');
    if(setupState)renderRadios(setupState.network);
    const hotspot=stats.radios.find(r=>r.name==='ysap0');
    $('radioCards').replaceChildren(...stats.radios.filter(r=>r!==hotspot).map(r=>{
      const card=radioCard(r);
      if(hotspot&&r===builtInRadio){
        const note=document.createElement('p');
        note.textContent=[setupCopy[language].oneHotspot,hotspot.ssid,hotspot.ip,(hotspot.clients||0)+(es?' clientes':' clients')].join(' · ');
        card.append(note);
      }
      return card;
    }));
    $('radioUpdated').textContent=(es?'Actualizado ':'Updated ')+new Date(stats.at*1000).toLocaleTimeString();
    if(!testingSpeed){
      const selected=select.value;
      if([...select.options].map(o=>o.value).join()!==stats.uplinks.join()){
        select.replaceChildren();
        for(const name of stats.uplinks){
          const radio=stats.radios.find(r=>r.name===name);
          select.add(new Option(name+' · '+(radio?radio.ssid||'Wi-Fi':'Ethernet'),name));
        }
        if(stats.uplinks.includes(selected))select.value=selected;
      }
      $('speedStart').disabled=!select.value;
      if(!select.value)$('speedResult').textContent=es?'Sin conexión de salida':'No uplink connected';
    }
  }catch(e){
    builtInRadio=null;
    if(setupState)renderRadios(setupState.network);
    $('radioUpdated').textContent=e.message;
  }
  finally{checkingRadios=false}
}
$('speedForm').onsubmit=async e=>{
  e.preventDefault();
  if(testingSpeed)return;
  const select=$('speedLink'),result=$('speedResult');
  testingSpeed=select.disabled=$('speedStart').disabled=true;
  result.textContent=setupCopy[language].vTesting;
  try{
    const data=await api('/api/network/speed',{interface:select.value});
    result.textContent=select.value+' · ↓ '+(data.down??'—')+' Mbps · ↑ '+(data.up??'—')+' Mbps';
  }catch(error){result.textContent=error.message}
  finally{testingSpeed=select.disabled=$('speedStart').disabled=false}
};
setInterval(refreshRadios,6000);

Object.assign(setupCopy.en,{reolinkNav:'Reolink',cameraReload:'Reload settings'});
Object.assign(setupCopy.es,{reolinkNav:'Reolink',cameraReload:'Recargar ajustes'});
setupCopy.en.viewDescriptions.reolink='Adjust the camera while watching live snapshots.';
setupCopy.es.viewDescriptions.reolink='Ajusta la cámara con imágenes en directo.';

let cameraLoading=false;
function loadCameraPanel(){
  if(window.reolinkPanel)return window.reolinkPanel.startCamera();
  if(cameraLoading)return;
  cameraLoading=true;
  const script=document.createElement('script');
  script.src='/api/reolink/panel.js';
  script.onload=()=>{cameraLoading=false};
  script.onerror=()=>{
    cameraLoading=false;
    document.querySelector('[data-page="reolink"]').textContent=setupCopy[language].deviceLost;
  };
  document.head.append(script);
}
