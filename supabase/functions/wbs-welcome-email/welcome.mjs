const API='https://writersblockstudios.com/google-api-key-setup.html';
const LOGIN='https://writersblock-studios.streamlit.app/';
const email=value=>typeof value==='string'&&/^[^\s<>@,;]+@[^\s<>@,;]+\.[^\s<>@,;]+$/.test(value);
const escape=value=>String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
export function welcomeMessage(event){
 if(!event||!email(event.recipient)||!['trial','developer','studio'].includes(event.edition))throw Error('INVALID_WELCOME');
 let paragraphs,edition;
 if(event.edition==='trial'){
   const expires=new Date(event.trial_expires_at);
   if(!Number.isFinite(expires.valueOf()))throw Error('INVALID_TRIAL_EXPIRY');
   edition='7-Day Trial';
   paragraphs=[`Your Trial ends ${expires.toISOString().replace('T',' ').replace('.000Z',' UTC')}.`,
     'Your Trial includes 25 free Writer Credits or seven days, whichever comes first, for Short Story development in Stages 1–3: Concept Development, Plot Architecture and Scene Scripting.',
     'If credits run out before day seven, use your own Gemini API key or get one to continue eligible AI use for the remaining Trial days. You can use the same key after upgrading. Google charges for personal-key use separately.',
     'Save, update and reload one project. Your saved work is preserved for paid continuation. Trial access always ends after seven days; upgrade to Developer or Studio to continue.'];
 }else{
   edition=event.edition==='developer'?'Developer Edition':'Studio Edition';
   paragraphs=[`Your ${edition} access is confirmed.`,
     event.edition==='developer'?'Your membership includes all 11 writing formats, Stages 1–4, 5 active projects and 5 retained project revisions, with eligible working-draft output.':'Your membership includes all 11 writing formats and all six stages, with no membership project or revision cap. Final output retains the application’s review and approval requirements.',
     'Use your own Gemini API key for Quill and other AI features. Open Credits & API Access above Project Management, enter your key, authorize its use and select Activate My API Key. Google usage charges are separate from your WBS membership. Manual writing and eligible saving do not require a key.'];
 }
 const test=event.is_test===true;
 const subject=(test?'TEST — ':'')+'Welcome to WritersBlock Studios — '+edition;
 const testNote='TEST PREVIEW ONLY: No account or Trial was created. No payment or Writer Credits were changed. The Trial date below is illustrative. Automatic customer welcomes remain disabled.';
 const text=[...(test?[testNote]:[]),'Welcome to WritersBlock Studios!',...paragraphs,'Open WritersBlock Studios: '+LOGIN,'Gemini API Key Setup: '+API,'Questions? writersblock@baysidegraphics.com'].join('\n\n');
 const html=(test?'<p><strong>'+testNote+'</strong></p>':'')+'<h2>Welcome to WritersBlock Studios!</h2>'+paragraphs.map(p=>'<p>'+escape(p)+'</p>').join('')+
   '<p><a href="'+LOGIN+'">Open WritersBlock Studios</a></p><p><a href="'+API+'">Gemini API Key Setup</a></p><p>Questions? writersblock@baysidegraphics.com</p>';
 return {to:event.recipient,subject,content:text,html};
}
export function smtpConfiguration(env){
 const config={host:env('WBS_SES_SMTP_HOST'),port:Number(env('WBS_SES_SMTP_PORT')||'587'),username:env('WBS_SES_SMTP_USERNAME'),password:env('WBS_SES_SMTP_PASSWORD'),sender:env('WBS_SES_FROM')};
 if(config.host!=='email-smtp.us-east-2.amazonaws.com'||![587,2587].includes(config.port)||!config.username||!config.password||config.sender!=='no-reply@writersblockstudios.com')throw Error('SES_CONFIGURATION_REQUIRED');
 return config;
}
export function smtpOptions(config){
 return {host:config.host,port:config.port,secure:false,requireTLS:true,tls:{rejectUnauthorized:true,minVersion:'TLSv1.2'},
   auth:{user:config.username,pass:config.password},pool:false,logger:false,debug:false,transactionLog:false,
   disableFileAccess:true,disableUrlAccess:true,connectionTimeout:10000,greetingTimeout:10000,socketTimeout:20000};
}
export async function sendWelcome(event,config,createClient){
 const message=welcomeMessage(event);
 const client=createClient(smtpOptions(config));
 try{const result=await client.sendMail({to:message.to,subject:message.subject,text:message.content,html:message.html,from:'WritersBlock Studios <'+config.sender+'>',replyTo:'writersblock@baysidegraphics.com'});return result?.accepted?.some(address=>String(address).toLowerCase()===event.recipient.toLowerCase())?'accepted':'uncertain';}
 catch{return 'uncertain';}
 finally{try{await client.close();}catch{}}
}
