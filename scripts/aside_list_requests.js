const pd = await openTab('https://anubhav.trai.gov.in/citizen/my-speed/dashboard');
await sleep(12000);
await pd.screenshot({path:'./artifacts/anubhav_dashboard_default.png'});
const ents = await pd.evaluate(()=>performance.getEntriesByType('resource').map(e=>e.initiatorType+' '+e.name).filter(n=>!/googleapis|gstatic|_next\/static|\.png|\.woff|\.svg|\.css|\.jpg/.test(n)));
console.log(ents.join('\n'));
