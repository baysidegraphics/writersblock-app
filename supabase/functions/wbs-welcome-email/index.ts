import nodemailer from 'npm:nodemailer@10.6.10';
import {smtpConfiguration,smtpOptions,sendWelcome} from './welcome.mjs';
const base=Deno.env.get('SUPABASE_URL')||'',service=Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')||'';
async function queue(token:string,op:string,args:object={}){
 const test=op.startsWith('test_');
 const r=await fetch(base+'/rest/v1/rpc/'+(test?'wbs_welcome_owner_test':'wbs_welcome_email_worker'),{method:'POST',redirect:'error',signal:AbortSignal.timeout(10000),
   headers:{apikey:service,Authorization:'Bearer '+service,'Content-Type':'application/json'},
   body:JSON.stringify({p_token:token,p_op:test?op.slice(5):op,p_args:args})});
 if(!r.ok)throw Error('WELCOME_STORE_UNAVAILABLE');return r.json();
}
Deno.serve(async(req:Request)=>{
 const token=(req.headers.get('Authorization')||'').replace(/^Bearer /,'');
 if(req.method!=='POST'||!service||!token)return new Response(null,{status:401});
 let status;
 try{status=await queue(token,'status');}catch{return new Response(null,{status:403});}
 let test=false,verify=false;
 try{const body=await req.json();if(!body||typeof body!=='object'||Array.isArray(body)||Object.keys(body).some(k=>!['test','verify'].includes(k))||(body.test!==undefined&&typeof body.test!=='boolean')||(body.verify!==undefined&&typeof body.verify!=='boolean')||(body.test&&body.verify))return new Response(null,{status:400});test=body.test===true;verify=body.verify===true;}catch{return new Response(null,{status:400});}
 if(!test&&!verify&&(!status?.sending_enabled||Deno.env.get('WBS_WELCOME_EMAIL_ENABLED')!=='true'))return Response.json({enabled:false});
 let config;
 try{config=smtpConfiguration(name=>Deno.env.get(name)||'');}catch{return Response.json({error:'SES_CONFIGURATION_REQUIRED'},{status:503});}
 if(verify){
   const transport=nodemailer.createTransport(smtpOptions(config));
   try{await transport.verify();return Response.json({smtp_verified:true,email_sent:false});}
   catch(error){const allowed=['EAUTH','ETLS','ECONNECTION','EDNS','ETIMEDOUT','ESOCKET'];return Response.json({smtp_verified:false,email_sent:false,reason:allowed.includes(error.code)?error.code:'SMTP_VERIFICATION_FAILED'},{status:503});}
   finally{transport.close();}
 }
 let event;
 try{
   // Caller cannot supply recipients, editions, templates or message text.
   event=await queue(token,test?'test_claim':'claim');if(!event)return Response.json({pending:false});
 }catch{return Response.json({error:'WELCOME_QUEUE_UNAVAILABLE'},{status:503});}
 let state='uncertain';
 try{state=await sendWelcome(event,config,options=>nodemailer.createTransport(options));}catch{}
 try{await queue(token,test?'test_result':'result',{id:event.id,state});}catch{return Response.json({error:'WELCOME_RESULT_UNRESOLVED'},{status:503});}
 return Response.json({result:state});
});
