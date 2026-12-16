const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const {pathToFileURL} = require("node:url");
const puppeteer = require("puppeteer-core");

const www = path.resolve(__dirname,"../../app/src/main/assets/www");
const url = pathToFileURL(path.join(www,"index.html")).href;
const assets = JSON.parse(fs.readFileSync(path.join(www,"img/themes/SOURCES.json"),"utf8"));
const demo = {v:1,hero:{name:"Avery",body:0,skin:0,hair:1},tut:"done",tasks:[
  {id:"open1",text:"Return the library books",note:"Drop them off on the way home.",created:1},
  {id:"open2",text:"Sort the weekend plans",note:"Pick a day before booking anything.",created:2},
  {id:"open3",text:"Water the plants",created:3},
  {id:"finished1",text:"Example completed quest",done:true,rating:5,created:4,doneAt:4},
  {id:"finished2",text:"Another completed quest",done:true,rating:5,created:5,doneAt:5}
]};
const setting = async page => {await page.click("#settingsBtn");await page.click('[data-act="themes"]');};
const state = page => page.evaluate(()=>JSON.parse(localStorage.getItem("questlog-data")));
const theme = page => page.$eval("html", node => node.dataset.theme);
async function seed(page,data) {
  await page.goto(url);
  await page.evaluate(data=>localStorage.setItem("questlog-data",JSON.stringify(data)),data);
  await page.reload();
}

(async()=>{
  const b=await puppeteer.launch({executablePath:process.env.CHROME_PATH||"/usr/bin/google-chrome",args:["--no-sandbox","--allow-file-access-from-files"]});
  try {
    const p=await b.newPage(), errors=[];
    p.on("pageerror",e=>errors.push(e.message));
    await p.setViewport({width:390,height:680,deviceScaleFactor:2});
    await seed(p,demo);
    assert.equal(await theme(p),"tavern");
    assert.equal((await state(p)).prefs.themeLevel,2,"Older saves unlock existing milestones");
    await setting(p);
    assert.equal(await p.$$eval("[data-theme-choice]",elems=>elems.length),12);
    assert.equal(await p.$eval('[data-theme-choice="arcane"]',e=>e.disabled),true);
    await p.click('[data-theme-choice="grove"]');
    assert.equal(await theme(p),"grove");
    assert.equal((await state(p)).prefs.theme,"grove");
    await p.reload();
    assert.equal(await theme(p),"grove");
    await p.click('.tab[data-view="log"]');
    await p.click(".entry .undo");
    assert.equal(await p.$eval("#hudLevel",e=>e.textContent),"LV 1");
    assert.equal(await theme(p),"grove");
    assert.equal((await state(p)).prefs.themeLevel,2);
    await setting(p);
    assert.equal(await p.$eval('[data-theme-choice="grove"]',e=>e.disabled),false);
    await p.click('[data-theme-choice="classic"]');
    assert.equal(await theme(p),"classic");
    assert.equal(await p.$eval(".board-heading",e=>getComputedStyle(e).display),"none");
    await seed(p,{...demo,tasks:demo.tasks.slice(0,3),prefs:{theme:"arcane",themeLevel:1}});
    assert.equal(await theme(p),"tavern","A locked selection in an imported file falls back safely");
    await seed(p,{...demo,tasks:demo.tasks.slice(0,3).concat({id:"one-done",text:"First step",done:true,rating:5,created:4,doneAt:4})});
    await p.click(".q-check");
    await p.click('[aria-label="Difficulty 5"]');
    await p.waitForSelector("#levelUp:not([hidden])",{timeout:5000});
    await p.click("#luOk");
    if (await p.$("#loot:not([hidden])")) await p.click("#lootOk");
    assert.equal((await state(p)).prefs.themeLevel,2,"Completing a quest unlocks a milestone");
    const snapshots=process.env.SHOTS_DIR;
    if(snapshots)fs.mkdirSync(snapshots,{recursive:true});
    const sample = {...demo,prefs:{theme:"tavern",themeLevel:30}};
    for(const id of Object.keys(assets.themes).concat("classic")) {
      await p.setViewport({width:320,height:650,deviceScaleFactor:1});
      await seed(p,{...sample,prefs:{...sample.prefs,theme:id}});
      assert.equal(await theme(p),id);
      assert.equal(await p.$eval("html",e=>e.scrollWidth),320);
      const geometry=await p.evaluate(()=>{
        const box=document.querySelector(".q-check").getBoundingClientRect();
        const field=document.querySelector("#newQuest").getBoundingClientRect();
        return [box.width,box.height,field.width];
      });
      assert.ok(geometry[0]>=44&&geometry[1]>=44&&geometry[2]>120);
      if(id!=="classic") {
        const read = await p.evaluate(async id=>{
          const check = new Image();
          check.src="img/themes/"+id+".png";
          await check.decode();
          const raw = s=>s.match(/[\d.]+/g).slice(0,3).map(Number);
          const lum = s=>raw(s).map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4).reduce((sum,v,i)=>sum+v*[.2126,.7152,.0722][i],0);
          const ratio=(a,b)=>{const vals=[lum(a),lum(b)].sort((a,b)=>b-a);return (vals[0]+.05)/(vals[1]+.05);};
          const card=getComputedStyle(document.querySelector(".quest"));
          const notes=getComputedStyle(document.querySelector(".q-note"));
          return [check.naturalWidth,ratio(card.color,card.backgroundColor),ratio(notes.color,card.backgroundColor),getComputedStyle(document.body).backgroundImage.includes(id+".png")];
        },id);
        assert.ok(read[0]>0&&read[1]>=4.5&&read[2]>=4.5&&read[3],id+" art and contrast");
      }
      if(snapshots) {
        await p.setViewport({width:390,height:680,deviceScaleFactor:2});
        await p.evaluate(()=>document.fonts.ready);
        await p.screenshot({path:path.join(snapshots,"theme-"+id+".png")});
      }
    }
    await setting(p);
    for(const id of Object.keys(assets.themes)) assert.equal(await p.$eval('[data-theme-choice="'+id+'"]',e=>e.disabled),false);
    assert.deepEqual(errors,[]);
    console.log("PASS: 12 themes, full-size assets, contrast, 320px layout, unlocks, Classic, and persistence.");
  }finally{await b.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
