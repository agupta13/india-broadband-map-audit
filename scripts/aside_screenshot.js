const p1 = await openTab('https://anubhav.trai.gov.in/citizen/my-speed/dashboard');
await sleep(10000);
const b1 = await p1.screenshot({type:'jpeg', quality:70});
console.log('IMG1 ' + b1.toString('base64'));
await p1.getByRole('radio',{name:'Fixed broadband'}).click();
await sleep(8000);
const b2 = await p1.screenshot({type:'jpeg', quality:70});
console.log('IMG2 ' + b2.toString('base64'));
