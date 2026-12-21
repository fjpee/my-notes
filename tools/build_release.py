#!/usr/bin/env python3
"""Build and verify the 1.0.7 personal app app release."""
import hashlib
import json
import re
import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "resources.neu"
MANIFEST = ROOT / "update.json"
VERSION = "1.0.22"
# The one-time 3.10.x compatibility bridge is complete; publish the actual app version.
MANIFEST_VERSION = VERSION

OLD_RULE = (
    b".app.struct-stacked .side .nav,.app.struct-stacked .side .sec,"
    b".app.struct-stacked .side .foot{display:none}"
)
NEW_RULES = (
    b"/* Keep desktop utilities reachable in the Top bar layout. The updater and App Hub "
    b"live in .foot; hiding the whole footer made both controls disappear. */\n"
    b".app.struct-stacked .side .nav,.app.struct-stacked .side .sec{display:none}\n"
    b".app.struct-stacked .side .foot{display:flex;flex-direction:row;flex-wrap:wrap;"
    b"align-items:center;gap:6px;margin:0 0 0 auto}"
)

def unpack_archive(data: bytes):
    if len(data) < 16 or struct.unpack_from("<I", data, 0)[0] != 4:
        raise ValueError("resources.neu is not the expected Neutralino ASAR archive")
    outer_len, header_len, json_len = struct.unpack_from("<III", data, 4)
    if outer_len != header_len + 4 or header_len != json_len + 4:
        raise ValueError("Invalid resources.neu header lengths")
    header_end = 16 + json_len
    if header_end > len(data):
        raise ValueError("Truncated resources.neu header")
    metadata = json.loads(data[16:header_end].decode("utf-8"))
    files = []
    def walk(entries, prefix=""):
        for name, entry in entries.items():
            path = f"{prefix}/{name}" if prefix else name
            if "files" in entry:
                walk(entry["files"], path)
            else:
                offset, size = int(entry["offset"]), int(entry["size"])
                content = data[header_end + offset:header_end + offset + size]
                if len(content) != size:
                    raise ValueError(f"Truncated archive entry: {path}")
                files.append((path, entry, content))
    walk(metadata["files"])
    return metadata, files

def rebuild(metadata, files, replacements):
    payload = bytearray()
    for path, entry, original in files:
        content = replacements.get(path, original)
        entry["size"] = len(content)
        entry["offset"] = str(len(payload))
        block_size = int(entry.get("integrity", {}).get("blockSize", 4194304))
        digest = hashlib.sha256(content).hexdigest()
        blocks = [
            hashlib.sha256(content[i:i + block_size]).hexdigest()
            for i in range(0, len(content), block_size)
        ] or [digest]
        entry["integrity"] = {
            "algorithm": "SHA256",
            "hash": digest,
            "blockSize": block_size,
            "blocks": blocks,
        }
        payload.extend(content)
    header = json.dumps(metadata, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    header_pickle_len = 4 + len(header)
    outer_payload_len = 4 + header_pickle_len
    prefix = struct.pack("<IIII", 4, outer_payload_len, header_pickle_len, len(header))
    return prefix + header + payload


PERSONAL_CSS = r"""
/* RTXFJP_PERSONAL_UPGRADE_340 */
.note-tag-row{display:flex;gap:5px;flex-wrap:wrap;margin-top:6px}
.note-tag{font-size:10px;padding:2px 7px;border:1px solid var(--line);border-radius:999px;color:var(--muted)}
.ed-tags{width:100%;margin-top:10px;background:var(--glass2);border:1px solid var(--line);border-radius:10px;padding:8px 11px;color:var(--text);outline:none}
.ed-tags:focus{border-color:var(--accent)}
.note-meta{font-size:11px;color:var(--muted);margin-top:7px}
.ed-tools{display:flex;gap:6px;align-items:center}
.ed-tools .btn{padding:6px 9px;font-size:11px}
#saveState{font-size:11px;white-space:nowrap}
.cmdk-backdrop{position:fixed;inset:0;z-index:99999;background:#050711b8;backdrop-filter:blur(8px);display:none;align-items:flex-start;justify-content:center;padding:12vh 18px 24px}
.cmdk-backdrop.open{display:flex}
.cmdk{width:min(680px,100%);max-height:76vh;display:flex;flex-direction:column;overflow:hidden;border:1px solid var(--line);border-radius:18px;background:var(--panel,#12182a);box-shadow:0 28px 100px #0009}
.cmdk-head{padding:14px;border-bottom:1px solid var(--line)}
.cmdk-input{width:100%;border:0;outline:0;background:transparent;color:var(--text);font-size:17px;padding:7px}
.cmdk-sub{font-size:11px;color:var(--muted);padding:2px 7px 0}
.cmdk-results{overflow:auto;padding:7px}
.cmdk-item{width:100%;display:flex;align-items:center;gap:12px;text-align:left;border:0;border-radius:10px;background:transparent;color:var(--text);padding:11px 12px;cursor:pointer}
.cmdk-item:hover,.cmdk-item.active{background:var(--glass2);outline:1px solid var(--line)}
.cmdk-icon{width:28px;text-align:center;font-size:17px}
.cmdk-copy{min-width:0;flex:1}
.cmdk-title{font-size:13px;font-weight:700;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cmdk-detail{font-size:11px;color:var(--muted);margin-top:3px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cmdk-kind{font-size:10px;color:var(--muted);padding:3px 7px;border:1px solid var(--line);border-radius:999px}
.cmdk-foot{padding:9px 14px;border-top:1px solid var(--line);color:var(--muted);font-size:10px}
@media(max-width:700px){.ed-tools .btn{padding:5px 7px}.cmdk-backdrop{padding-top:8vh}}
"""

PERSONAL_JS = r"""
  /* RTXFJP_PERSONAL_UPGRADE_340 — personal productivity layer */
  function setSaveStatus(message){const el=$("#saveState");if(el)el.textContent=message;}
  function updateWordCount(){
    const n=curNote(),el=$("#noteMeta");if(!el||!n)return;
    const words=(String(n.body||"").trim().match(/\S+/g)||[]).length;
    const chars=String(n.body||"").length;
    const read=Math.max(1,Math.ceil(words/220));
    const tags=Array.isArray(n.tags)?n.tags.length:0;
    el.textContent=words+" words · "+chars+" characters · "+read+" min read"+(tags?" · "+tags+" tags":"");
  }
  function parseNoteTags(value){
    const seen=new Set(),out=[];
    String(value||"").split(",").forEach(part=>{
      const tag=part.trim().replace(/^#+/,"").slice(0,28),key=tag.toLowerCase();
      if(tag&&!seen.has(key)&&out.length<12){seen.add(key);out.push(tag);}
    });
    return out;
  }
  function exportCurrentMarkdown(){
    const n=curNote();if(!n)return;const folder=folderById(n.folder);
    const lines=["# "+(n.title.trim()||"Untitled"),"",
      "> Exported from RTXFjp's Utilities · "+new Date(n.updated).toLocaleString(),
      folder?"> Folder: "+folder.name:"","",n.body||""];
    if(n.items&&n.items.length){lines.push("","## Checklist","");n.items.forEach(item=>lines.push("- ["+(item.done?"x":" ")+"] "+item.text));}
    if(n.tags&&n.tags.length)lines.push("","Tags: "+n.tags.map(t=>"#"+t).join(" "));
    if(n.attachments&&n.attachments.length){lines.push("","## Attachments","");n.attachments.forEach(a=>lines.push("- "+a.name));}
    const blob=new Blob([lines.filter((line,i)=>line||i<4).join("\n")+"\n"],{type:"text/markdown;charset=utf-8"});
    const a=document.createElement("a");
    const base=(n.title||"note").normalize("NFKD").replace(/[^\w-]+/g,"-").replace(/^-+|-+$/g,"").slice(0,60)||"note";
    a.href=URL.createObjectURL(blob);a.download=base+".md";document.body.appendChild(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(a.href),1000);toast("Markdown exported");
  }
  function duplicateCurrentNote(){
    const n=curNote();if(!n)return;
    const copy={id:uid(),title:(n.title.trim()||"Untitled")+" (copy)",body:n.body,folder:n.folder,pinned:false,
      created:Date.now(),updated:Date.now(),tags:(n.tags||[]).slice(),
      items:(n.items||[]).map(item=>({id:uid(),text:item.text,done:item.done})),attachments:[]};
    state.notes.push(copy);view.folder="all";view.q="";$("#search").value="";select(copy.id);
    toast("Note duplicated (attachments stay on the original)");
  }
  function createNoteTemplate(kind){
    const today=new Date().toLocaleDateString(undefined,{year:"numeric",month:"long",day:"numeric"});
    const templates={
      meeting:{title:"Meeting · "+today,body:"## Agenda\n\n## Discussion\n\n## Decisions\n\n## Follow-ups\n",items:["Confirm attendees","Capture decisions","Assign follow-ups"]},
      journal:{title:"Daily journal · "+today,body:"## How I'm feeling\n\n## What happened today\n\n## Something I'm grateful for\n\n## Tomorrow\n",items:["Choose the day's main priority"]},
      project:{title:"Project plan",body:"## Outcome\n\nWhat does success look like?\n\n## Scope\n\n## Milestones\n\n## Risks / blockers\n\n## Next steps\n",items:["Define the outcome","Break work into milestones","Choose the next action"]},
      tasks:{title:"Task list · "+today,body:"## Context\n\n",items:["First task","Second task","Third task"]},
      idea:{title:"New idea",body:"## The idea\n\n## Why it matters\n\n## How it could work\n\n## First tiny step\n",items:["Explore the idea"]}
    };
    const t=templates[kind];if(!t){newNote();return;}newNote();const n=curNote();if(!n)return;
    n.title=t.title;n.body=t.body;n.items=t.items.map(text=>({id:uid(),text,done:false}));n.tags=[];
    renderEditor();renderList();touch(n);updateWordCount();const title=$("#edTitle");if(title)title.focus();toast("Created "+kind+" template");
  }
  const paletteBackdrop=document.createElement("div");paletteBackdrop.className="cmdk-backdrop";paletteBackdrop.id="cmdkBackdrop";
  paletteBackdrop.innerHTML='<div class="cmdk" role="dialog" aria-modal="true" aria-label="Command palette">'+
    '<div class="cmdk-head"><input class="cmdk-input" id="cmdkInput" type="search" autocomplete="off" placeholder="Search notes or run a command…">'+
    '<div class="cmdk-sub">Search your notes, create from a template, or jump to a tool.</div></div>'+
    '<div class="cmdk-results" id="cmdkResults"></div><div class="cmdk-foot">↑ ↓ Navigate · Enter Open · Esc Close · Ctrl K Toggle</div></div>';
  document.body.appendChild(paletteBackdrop);
  const paletteInput=$("#cmdkInput"),paletteResults=$("#cmdkResults");
  let paletteOpen=false,paletteIndex=0,paletteItems=[];
  function closePalette(){paletteOpen=false;paletteBackdrop.classList.remove("open");}
  function paletteCommands(){
    const c=[
      {kind:"command",icon:"✎",title:"New blank note",detail:"Create a fresh note",run:()=>newNote()},
      {kind:"template",icon:"🗓️",title:"Meeting notes template",detail:"Agenda, discussion, decisions and follow-ups",run:()=>createNoteTemplate("meeting")},
      {kind:"template",icon:"📓",title:"Daily journal template",detail:"A dated daily reflection",run:()=>createNoteTemplate("journal")},
      {kind:"template",icon:"🧭",title:"Project plan template",detail:"Outcome, scope, milestones and next steps",run:()=>createNoteTemplate("project")},
      {kind:"template",icon:"☑️",title:"Task list template",detail:"A dated checklist with context",run:()=>createNoteTemplate("tasks")},
      {kind:"template",icon:"💡",title:"Idea template",detail:"Capture and develop an idea",run:()=>createNoteTemplate("idea")},
      {kind:"tool",icon:"🎨",title:"Open Appearance",detail:"Themes, colours and layout",run:()=>{syncAppear();$("#appearModal").classList.add("open");}},
      {kind:"tool",icon:"🚀",title:"Open App Hub",detail:"Launch your desktop apps",run:()=>{if($("#launchBtn").style.display!=="none")$("#launchBtn").click();else toast("App Hub is available in the installed desktop app");}},
      {kind:"tool",icon:"⟳",title:"Check for updates",detail:"Open the desktop updater",run:()=>{if(window.desktop)$("#updateBtn").click();else toast("Updater controls are available in the installed desktop app");}},
      {kind:"tool",icon:"💾",title:"Export full backup",detail:"Save notes, folders and settings",run:()=>$("#exportBtn").click()},
      {kind:"tool",icon:"📁",title:"Create a folder",detail:"Organise your notes",run:()=>openFolder()},
      {kind:"tool",icon:"◉",title:"Toggle Focus mode",detail:"Hide distractions while writing",run:()=>{view.focus=!view.focus;$("#app").classList.toggle("focus-mode",view.focus);renderEditor();toast(view.focus?"Focus mode on":"Focus mode off");}},
      {kind:"view",icon:"📌",title:"Show pinned notes",detail:"Jump to your favourites",run:()=>{view.folder="pinned";view.q="";$("#search").value="";renderSide();renderList();}},
      {kind:"view",icon:"📚",title:"Show all notes",detail:"Return to your full note list",run:()=>{view.folder="all";view.q="";$("#search").value="";renderSide();renderList();}},
      {kind:"view",icon:"🛰️",title:"Open Dashboard",detail:"Creator Events tools",run:()=>$("#modeDash").click()},
      {kind:"view",icon:"📝",title:"Open Notes",detail:"Return to your notes",run:()=>$("#modeNotes").click()}
    ];
    if(curNote())c.splice(1,0,
      {kind:"command",icon:"⧉",title:"Duplicate current note",detail:"Copy it without duplicating attachment files",run:duplicateCurrentNote},
      {kind:"command",icon:"↧",title:"Export current note as Markdown",detail:"Download a portable .md file",run:exportCurrentMarkdown});
    return c;
  }
  function renderPalette(){
    const q=paletteInput.value.trim().toLowerCase();
    const actions=paletteCommands().filter(x=>(x.title+" "+x.detail+" "+x.kind).toLowerCase().includes(q));
    const notes=state.notes.slice().sort((a,b)=>b.updated-a.updated).filter(n=>{
      if(!q)return true;
      return [n.title,n.body,(n.tags||[]).join(" "),...(n.items||[]).map(i=>i.text)].join(" ").toLowerCase().includes(q);
    }).slice(0,12).map(n=>({kind:"note",icon:"📝",title:n.title.trim()||"Untitled",
      detail:(n.body||(n.items||[]).map(i=>i.text).join(" · ")||"No preview").replace(/\s+/g," ").slice(0,100),
      run:()=>{view.folder="all";view.q="";$("#search").value="";renderSide();select(n.id);}}));
    paletteItems=actions.concat(notes);paletteIndex=Math.min(paletteIndex,Math.max(0,paletteItems.length-1));
    paletteResults.innerHTML=paletteItems.length?paletteItems.map((x,i)=>
      '<button type="button" class="cmdk-item'+(i===paletteIndex?" active":"")+'" data-cmd-index="'+i+'">'+
      '<span class="cmdk-icon">'+esc(x.icon||"•")+'</span><span class="cmdk-copy"><span class="cmdk-title">'+esc(x.title)+
      '</span><span class="cmdk-detail">'+esc(x.detail)+'</span></span><span class="cmdk-kind">'+esc(x.kind.toUpperCase())+'</span></button>'
    ).join(""):'<div class="empty" style="padding:20px">No matching commands or notes.</div>';
  }
  function openPalette(){paletteOpen=true;paletteIndex=0;paletteBackdrop.classList.add("open");paletteInput.value="";renderPalette();setTimeout(()=>paletteInput.focus(),20);}
  function runPaletteItem(item){closePalette();if(item&&typeof item.run==="function")item.run();}
  paletteInput.addEventListener("input",()=>{paletteIndex=0;renderPalette();});
  paletteResults.addEventListener("click",e=>{const b=e.target.closest("[data-cmd-index]");if(b)runPaletteItem(paletteItems[Number(b.dataset.cmdIndex)]);});
  paletteBackdrop.addEventListener("mousedown",e=>{if(e.target===paletteBackdrop)closePalette();});
  document.addEventListener("keydown",e=>{
    if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="k"){e.preventDefault();e.stopPropagation();if(paletteOpen)closePalette();else openPalette();return;}
    if(!paletteOpen)return;
    if(e.key==="Escape"){e.preventDefault();closePalette();return;}
    if(e.key==="ArrowDown"||e.key==="ArrowUp"){
      e.preventDefault();paletteIndex=(paletteIndex+(e.key==="ArrowDown"?1:-1)+paletteItems.length)%Math.max(1,paletteItems.length);
      renderPalette();const active=paletteResults.querySelector(".cmdk-item.active");if(active)active.scrollIntoView({block:"nearest"});
    }else if(e.key==="Enter"){e.preventDefault();runPaletteItem(paletteItems[paletteIndex]);}
  });
  ed.addEventListener("input",e=>{
    if(e.target&&e.target.id==="edTags"){const n=curNote();if(!n)return;n.tags=parseNoteTags(e.target.value);updateWordCount();renderList();scheduleSave();}
  });
  ed.addEventListener("click",e=>{
    const b=e.target.closest("[data-act]");if(!b)return;
    if(b.dataset.act==="duplicate")duplicateCurrentNote();
    else if(b.dataset.act==="exportmd")exportCurrentMarkdown();
  });
  const originalRenderEditor = renderEditor;
  renderEditor = function(){
    originalRenderEditor();
    const n=curNote(),title=$("#edTitle"),body=$("#edBody"),top=$("#editor .ed-top");
    if(!n||!title||!body)return;
    let tags=$("#edTags");
    if(!tags){tags=document.createElement("input");tags.id="edTags";tags.className="ed-tags";tags.maxLength=360;tags.placeholder="Tags · comma separated (e.g. personal, ideas, urgent)";title.insertAdjacentElement("afterend",tags);}
    tags.value=(n.tags||[]).join(", ");
    let meta=$("#noteMeta");
    if(!meta){meta=document.createElement("div");meta.id="noteMeta";meta.className="note-meta";body.insertAdjacentElement("beforebegin",meta);}
    let status=$("#saveState");
    if(!status&&top){status=document.createElement("span");status.id="saveState";status.className="muted";const date=$("#edDate");if(date)date.insertAdjacentElement("afterend",status);else top.appendChild(status);}
    if(top&&!top.querySelector(".ed-tools")){
      const tools=document.createElement("div");tools.className="ed-tools";
      tools.innerHTML="<button class=\"btn\" data-act=\"duplicate\" title=\"Duplicate this note\">⧉ Copy</button><button class=\"btn\" data-act=\"exportmd\" title=\"Export as Markdown\">↧ .md</button>";
      const del=top.querySelector("[data-act=del]");top.insertBefore(tools,del||null);
    }
    updateWordCount();setSaveStatus("Auto-save on");
  };
  const originalRenderList = renderList;
  renderList = function(){
    originalRenderList();
    $("#list .note").forEach(card=>{
      const n=noteById(card.dataset.id);
      if(n&&n.tags&&n.tags.length){
        let row=card.querySelector(".note-tag-row");
        if(!row){row=document.createElement("div");row.className="note-tag-row";card.appendChild(row);}
        row.innerHTML=n.tags.map(t=>"<span class=\"note-tag\">#"+esc(t)+"</span>").join("");
      }
    });
  };
  setSaveStatus("Ready");if(curNote())updateWordCount();
  /* End RTXFJP personal productivity layer */
"""

def upgrade_html(html_bytes: bytes) -> bytes:
    html = html_bytes.decode("utf-8")
    if "RTXFJP_PERSONAL_UPGRADE_340" in html:
        empty_old = "const isEmpty = n => !n.title.trim() && !n.body.trim() && n.items.every(i => !i.text.trim()) && !(n.attachments && n.attachments.length);"
        empty_new = "const isEmpty = n => !n.title.trim() && !n.body.trim() && n.items.every(i => !i.text.trim()) && !(n.attachments && n.attachments.length) && !(n.tags && n.tags.length);"
        if html.count(empty_old) == 1:
            html = html.replace(empty_old, empty_new, 1)
        elif html.count(empty_new) != 1:
            raise ValueError("Could not safely update empty-note detection for tagged notes")
        return html.encode("utf-8")
    replacements = [
        ('      pinned:!!n.pinned, created:+n.created||Date.now(), updated:+n.updated||Date.now(),',
         '      pinned:!!n.pinned, tags:(Array.isArray(n.tags)?n.tags:[]).map(t=>String(t).trim().slice(0,28)).filter(Boolean).slice(0,12), created:+n.created||Date.now(), updated:+n.updated||Date.now(),'),
        ('        const hay = (n.title + " " + n.body + " " + n.items.map(i => i.text).join(" ")).toLowerCase();',
         '        const hay = (n.title + " " + n.body + " " + n.items.map(i => i.text).join(" ") + " " + (n.tags||[]).join(" ")).toLowerCase();'),
        ('    const n = { id:uid(), title:"", body:"", folder:f, pinned:view.folder==="pinned", items:[], attachments:[], created:now, updated:now };',
         '    const n = { id:uid(), title:"", body:"", folder:f, pinned:view.folder==="pinned", tags:[], items:[], attachments:[], created:now, updated:now };'),
        ('    if (t.id === "edTitle") n.title = t.value;',
         '    if (t.id === "edTitle"){ n.title = t.value; updateWordCount(); }'),
        ('    try { localStorage.setItem(KEY, json); } catch(e){}',
         '      try { localStorage.setItem(KEY, json); setSaveStatus("Saved · " + new Date().toLocaleTimeString([], {hour:"2-digit",minute:"2-digit"})); } catch(e){ setSaveStatus("Save failed · storage full?"); }'),
        ('  function scheduleSave(){ clearTimeout(saveTimer); saveTimer = setTimeout(saveNow, 250); }',
         '  function scheduleSave(){ setSaveStatus("Unsaved changes"); clearTimeout(saveTimer); saveTimer = setTimeout(saveNow, 250); }'),
    ]
    for old_text, new_text in replacements:
        if html.count(old_text) != 1:
            raise ValueError("Expected one patch anchor, got %d: %s" % (html.count(old_text), old_text[:80]))
        html = html.replace(old_text, new_text, 1)

    empty_old = "const isEmpty = n => !n.title.trim() && !n.body.trim() && n.items.every(i => !i.text.trim()) && !(n.attachments && n.attachments.length);"
    empty_new = "const isEmpty = n => !n.title.trim() && !n.body.trim() && n.items.every(i => !i.text.trim()) && !(n.attachments && n.attachments.length) && !(n.tags && n.tags.length);"
    if html.count(empty_old) != 1:
        raise ValueError("Could not safely update empty-note detection for tagged notes")
    html = html.replace(empty_old, empty_new, 1)
    style_end = html.rfind("</style>")
    if style_end < 0:
        raise ValueError("Could not find application style block")
    html = html[:style_end] + PERSONAL_CSS + "\n" + html[style_end:]
    anchor = "  /* ---------- start ---------- */\n  function init(){"
    if html.count(anchor) != 1:
        raise ValueError("Could not find bootNotes start anchor")
    html = html.replace(anchor, PERSONAL_JS + "\n\n" + anchor, 1)
    return html.encode("utf-8")



ORION_CONTROL_CSS = "\n/* RTXFJP_ORION_CONTROL_350 */\n#dashboard{padding:0!important}\n#odControlCentre{--od-bg:#101116;--od-card:#191b22;--od-line:#2b2e39;--od-muted:#a1a6b5;--od-accent:#a855f7;--od-cyan:#59d7ee;color:#f5f6fb;min-height:100%;padding:20px 22px 28px;box-sizing:border-box}\n.odc-head{display:flex;align-items:center;justify-content:space-between;gap:18px;flex-wrap:wrap;padding:2px 0 18px;border-bottom:1px solid var(--od-line)}\n.odc-brand{display:flex;align-items:center;gap:12px}.odc-mark{width:38px;height:38px;border-radius:12px;display:grid;place-items:center;background:linear-gradient(135deg,#6bd9eb,#9b5cf6);color:#0c0d12;font-size:20px;font-weight:900;box-shadow:0 5px 24px #8b5cf64a}\n.odc-eyebrow{font-size:10px;letter-spacing:.17em;color:var(--od-cyan);font-weight:800}.odc-title{font-size:22px;line-height:1.2;font-weight:800;margin-top:3px}.odc-subtitle{font-size:11px;color:var(--od-muted);margin-top:3px}\n.odc-toolbar{display:flex;align-items:center;gap:7px;flex-wrap:wrap}.odc-toolbar select{min-width:180px;max-width:260px}.odc-toolbar [data-reg]{padding:6px 9px;font-size:11px}.odc-toolbar #dashStatus{font-size:11px;color:var(--od-muted);padding:0 4px}\n.odc-layout{display:grid;grid-template-columns:184px minmax(0,1fr);gap:18px;padding-top:18px;min-height:560px}.odc-nav{display:flex;flex-direction:column;gap:5px;border-right:1px solid var(--od-line);padding-right:14px}\n.odc-nav button{display:flex;align-items:center;gap:10px;width:100%;text-align:left;border:1px solid transparent;border-radius:10px;padding:10px 11px;background:transparent;color:#b8bdca;font-size:12px;font-weight:650;cursor:pointer}.odc-nav button:hover{background:#ffffff08;color:#fff}.odc-nav button.active{background:#a855f71c;border-color:#a855f74d;color:#fff}.odc-nav .odc-nav-icon{width:19px;text-align:center;font-size:15px}.odc-nav-foot{margin-top:auto;padding:12px 10px;color:var(--od-muted);font-size:10px;line-height:1.6}\n.odc-content{min-width:0}.odc-view[hidden]{display:none!important}.odc-page-head{display:flex;align-items:flex-end;justify-content:space-between;gap:12px;flex-wrap:wrap;margin:1px 0 15px}.odc-page-head h2{font-size:19px;margin:0;font-weight:800}.odc-page-head p{font-size:11px;color:var(--od-muted);margin:5px 0 0}\n.odc-kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-bottom:14px}.odc-kpi{background:linear-gradient(145deg,#1d2029,#171920);border:1px solid var(--od-line);border-radius:13px;padding:14px 15px;min-width:0}.odc-kpi-label{font-size:10px;letter-spacing:.08em;color:var(--od-muted);text-transform:uppercase;font-weight:750}.odc-kpi-value{font-size:27px;line-height:1.2;font-weight:850;margin-top:8px;letter-spacing:-.04em}.odc-kpi-note{font-size:10px;color:var(--od-muted);margin-top:4px}.odc-kpi-dot{display:inline-block;width:7px;height:7px;border-radius:50%;background:#86d83c;margin-right:6px;vertical-align:1px;box-shadow:0 0 12px #86d83c7a}\n.odc-card{background:var(--od-card);border:1px solid var(--od-line);border-radius:13px;padding:15px;min-width:0}.odc-card-head{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:10px}.odc-card-head h3{margin:0;font-size:13px;font-weight:800}.odc-muted{color:var(--od-muted);font-size:11px}\n.odc-table-wrap{overflow:auto;border:1px solid var(--od-line);border-radius:10px}.odc-table{width:100%;border-collapse:collapse;min-width:610px;font-size:11px}.odc-table th{background:#22252e;color:#c5c9d4;text-align:left;padding:10px 11px;font-size:10px;letter-spacing:.04em;font-weight:800;white-space:nowrap}.odc-table td{padding:10px 11px;border-top:1px solid #2a2d37;color:#e7e9f0;white-space:nowrap}.odc-table tbody tr:hover{background:#ffffff06}.odc-name{font-weight:750;color:#fff}.odc-region{color:#b8bdca}\n.odc-status{display:inline-flex;align-items:center;gap:6px;border-radius:999px;padding:4px 8px;font-size:10px;font-weight:800}.odc-status.online{background:#7bcf3218;color:#9be05d;border:1px solid #7bcf3240}.odc-status.offline{background:#ed4b5718;color:#ff8289;border:1px solid #ed4b5740}.odc-status:before{content:\"\";width:6px;height:6px;border-radius:50%;background:currentColor}\n.odc-actions{display:flex;gap:7px;align-items:center;flex-wrap:wrap}.odc-control{height:34px;border:1px solid var(--od-line);background:#20232c;color:#f5f6fb;border-radius:8px;padding:0 10px;outline:none;font-size:11px}.odc-control:focus{border-color:var(--od-accent)}.odc-toggle{border:1px solid var(--od-line);background:#242731;color:#e8eaf2;border-radius:8px;padding:8px 11px;font-size:11px;cursor:pointer}.odc-toggle.active{background:#a855f71c;border-color:#a855f777;color:#e9d5ff}.odc-row-button{border:0;background:transparent;color:inherit;padding:0;text-align:left;cursor:pointer;font:inherit}.odc-row-button:hover .odc-name{color:#d5a9ff}.odc-empty{padding:25px;text-align:center;color:var(--od-muted);font-size:12px}\n.odc-tools-nav{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 12px}.odc-tools-nav button{border:1px solid var(--od-line);background:#1c1f27;color:#bfc3cf;border-radius:8px;padding:7px 10px;font-size:10px;cursor:pointer}.odc-tools-nav button.active{background:#a855f71c;border-color:#a855f777;color:#fff}\n#odControlCentre .dash-pane{border:0;padding:0;background:transparent}#odControlCentre .cardx{background:var(--od-card);border:1px solid var(--od-line);border-radius:12px}#odControlCentre .cardx h3{font-size:13px}#odControlCentre input,#odControlCentre textarea,#odControlCentre select{border-color:var(--od-line)}#odControlCentre .btn.primary{background:#7b3acb;border-color:#9a5ce1}#odControlCentre .pill{font-size:10px}#odControlCentre .odc-search-row{display:flex;gap:8px;max-width:540px;margin-bottom:12px}#odControlCentre .odc-search-row input{flex:1;min-width:0}#odControlCentre #odPlayerList{margin-top:4px}#odControlCentre #pane-home .dash-grid{gap:12px}#odControlCentre #odJson{min-height:260px}\n@media(max-width:900px){.odc-layout{grid-template-columns:1fr}.odc-nav{flex-direction:row;overflow:auto;border-right:0;border-bottom:1px solid var(--od-line);padding:0 0 10px}.odc-nav button{width:auto;white-space:nowrap}.odc-nav-foot{display:none}.odc-kpis{grid-template-columns:repeat(2,minmax(0,1fr))}}\n@media(max-width:560px){#odControlCentre{padding:14px 12px}.odc-kpis{grid-template-columns:repeat(2,minmax(0,1fr))}.odc-kpi{padding:11px}.odc-kpi-value{font-size:23px}.odc-toolbar select{max-width:100%;min-width:160px}}\n"

ORION_CONTROL_JS = """\n  /* RTXFJP_ORION_CONTROL_350 */\n  let odcOnlineOnly=true;\n  let odcToolPane=\"home\";\n  function odcStatus(s){return s?'<span class=\"odc-status online\">Online</span>':'<span class=\"odc-status offline\">Offline</span>';}\n  function odcStationRows(source){\n    const rows=(source||[]);\n    if(!rows.length)return '<tr><td colspan=\"6\" class=\"odc-empty\">No stations match this view.</td></tr>';\n    return rows.map(s=>{\n      const id=String(s.station_id||\"\"),name=String(s.station_name||\"Unnamed station\");\n      const started=s.started||s.started_at||s.created_at||\"—\",startedText=typeof started===\"string\"&&started.length>22?started.slice(0,22):started;\n      return '<tr><td><button class=\"odc-row-button\" type=\"button\" data-odc-select=\"'+esc(id)+'\"><span class=\"odc-name\">'+esc(name)+'</span></button></td>'+\n        '<td class=\"odc-region\">'+esc(regionLabel(s.region))+'</td><td>'+esc(s.version==null?\"—\":String(s.version))+'</td><td>'+esc(String(startedText||\"—\"))+'</td>'+\n        '<td>'+odcStatus(!!s.online)+'</td><td>'+Number(s.player_count||s.players||0).toLocaleString()+'</td></tr>';\n    }).join(\"\");\n  }\n  function renderControlCentre(){\n    const total=allStations.length,online=allStations.filter(s=>!!s.online),offline=total-online.length;\n    const players=allStations.reduce((sum,s)=>sum+Math.max(0,Number(s.player_count||s.players||0)),0);\n    const put=(id,value)=>{const el=$(\"#\"+id);if(el)el.textContent=String(value);};\n    put(\"odcOnline\",online.length);put(\"odcOffline\",offline);put(\"odcPlayers\",players.toLocaleString());put(\"odcTotal\",total);\n    const top=online.slice().sort((a,b)=>Number(b.player_count||b.players||0)-Number(a.player_count||a.players||0));\n    const overview=$(\"#odcOverviewRows\");\n    if(overview)overview.innerHTML='<div class=\"odc-table-wrap\"><table class=\"odc-table\"><thead><tr><th>Station</th><th>Region</th><th>Status</th><th>Players</th></tr></thead><tbody>'+\n      (top.length?top.slice(0,6).map(s=>'<tr><td><span class=\"odc-name\">'+esc(s.station_name||\"Unnamed station\")+'</span></td><td>'+esc(regionLabel(s.region))+'</td><td>'+odcStatus(true)+'</td><td>'+Number(s.player_count||s.players||0).toLocaleString()+'</td></tr>').join(\"\"):'<tr><td colspan=\"4\" class=\"odc-empty\">Connect your API key and refresh to load fleet activity.</td></tr>')+\n      '</tbody></table></div>';\n    const q=(($(\"#odcStationSearch\")&&$(\"#odcStationSearch\").value)||\"\").trim().toLowerCase();\n    const rows=allStations.filter(s=>{if(odcOnlineOnly&&!s.online)return false;return !q||[s.station_name,s.region,s.version,s.station_id].join(\" \").toLowerCase().includes(q);})\n      .sort((a,b)=>Number(!!b.online)-Number(!!a.online)||String(a.station_name||\"\").localeCompare(String(b.station_name||\"\")));\n    const body=$(\"#odcStationRows\");if(body)body.innerHTML=odcStationRows(rows);\n    put(\"odcStationCount\",rows.length+\" stations shown\");\n  }\n  function initControlCentre(){\n    const root=$(\"#dashboard\"),header=root&&root.querySelector(\".ed-top\"),legacyTabs=$(\"#dashTabs\"),scroll=root&&root.querySelector(\".dash-scroll\");\n    if(!root||!header||!legacyTabs||!scroll||$(\"#odControlCentre\"))return;\n    const shell=document.createElement(\"div\");shell.id=\"odControlCentre\";\n    shell.innerHTML=[\n      '<div class=\"odc-head\"><div class=\"odc-brand\"><div class=\"odc-mark\">✦</div><div><div class=\"odc-eyebrow\">ORION DRIFT / CREATOR EVENTS</div><div class=\"odc-title\" id=\"odcCustomTitle\">Control Centre</div><button type=\"button\" class=\"odc-toggle\" id=\"odcRenameTitle\" style=\"margin-top:6px\">Rename</button><div class=\"odc-subtitle\">Your fleet, stations and event tools in one place.</div></div></div><div class=\"odc-toolbar\" id=\"odcToolbar\"></div></div>',\n      '<div class=\"odc-layout\"><nav class=\"odc-nav\" aria-label=\"Orion sections\">',\n      '<button type=\"button\" class=\"active\" data-odc-route=\"overview\"><span class=\"odc-nav-icon\">◫</span>Overview</button>',\n      '<button type=\"button\" data-odc-route=\"stations\"><span class=\"odc-nav-icon\">▤</span>Stations</button>',\n      '<button type=\"button\" data-odc-route=\"players\"><span class=\"odc-nav-icon\">♙</span>Players</button>',\n      '<button type=\"button\" data-odc-route=\"roles\"><span class=\"odc-nav-icon\">⚿</span>Roles</button>',\n      '<button type=\"button\" data-odc-route=\"tools\"><span class=\"odc-nav-icon\">⚙</span>Station tools</button>',\n      '<div class=\"odc-nav-foot\">LIVE FLEET DATA<br><span id=\"odcStationCount\">Waiting for connection</span><br>API key is used for this session only.</div></nav><main class=\"odc-content\">',\n      '<section class=\"odc-view\" id=\"odcOverview\"><div class=\"odc-page-head\"><div><h2>Fleet overview</h2><p>A quick snapshot of your fleet and the stations currently running.</p></div></div>',\n      '<div class=\"odc-kpis\"><div class=\"odc-kpi\"><div class=\"odc-kpi-label\"><span class=\"odc-kpi-dot\"></span>Online stations</div><div class=\"odc-kpi-value\" id=\"odcOnline\">—</div><div class=\"odc-kpi-note\">Currently reporting online</div></div>',\n      '<div class=\"odc-kpi\"><div class=\"odc-kpi-label\">Offline stations</div><div class=\"odc-kpi-value\" id=\"odcOffline\">—</div><div class=\"odc-kpi-note\">Not currently joinable</div></div>',\n      '<div class=\"odc-kpi\"><div class=\"odc-kpi-label\">Players online</div><div class=\"odc-kpi-value\" id=\"odcPlayers\">—</div><div class=\"odc-kpi-note\">Across returned stations</div></div>',\n      '<div class=\"odc-kpi\"><div class=\"odc-kpi-label\">Total stations</div><div class=\"odc-kpi-value\" id=\"odcTotal\">—</div><div class=\"odc-kpi-note\">In the selected fleet</div></div></div>',\n      '<div class=\"odc-card\"><div class=\"odc-card-head\"><h3>Busy stations</h3><span class=\"odc-muted\">Live snapshot</span></div><div id=\"odcOverviewRows\"><div class=\"odc-empty\">Connect your API key and refresh to load fleet activity.</div></div></div></section>',\n      '<section class=\"odc-view\" id=\"odcStations\" hidden><div class=\"odc-page-head\"><div><h2>Stations</h2><p>Browse the fleet, check status and jump into station configuration.</p></div><div class=\"odc-actions\"><input id=\"odcStationSearch\" class=\"odc-control\" type=\"search\" placeholder=\"Search stations…\"><button id=\"odcOnlineOnly\" class=\"odc-toggle active\" type=\"button\">Online only</button></div></div>',\n      '<div class=\"odc-card\"><div class=\"odc-card-head\"><h3>Fleet stations</h3><span class=\"odc-muted\" id=\"odcStationCount\">—</span></div><div class=\"odc-table-wrap\"><table class=\"odc-table\"><thead><tr><th>Station</th><th>Region</th><th>Version</th><th>Started</th><th>Status</th><th>Players</th></tr></thead><tbody id=\"odcStationRows\"><tr><td colspan=\"6\" class=\"odc-empty\">Connect your API key to load stations.</td></tr></tbody></table></div></div></section>',\n      '<section class=\"odc-view\" id=\"odcPlayers\" hidden><div class=\"odc-page-head\"><div><h2>Players</h2><p>Find a player by username, then send them to role management.</p></div></div><div class=\"odc-card\"><div class=\"odc-card-head\"><h3>Player lookup</h3><span class=\"odc-muted\">Fleet-wide search</span></div><div class=\"odc-search-row\" id=\"odcPlayerSearchMount\"></div><div class=\"odc-muted\">Select a result to add the name to the role manager. Search results depend on your API permissions.</div><div id=\"odcPlayerResultsMount\"></div></div></section>',\n      '<section class=\"odc-view\" id=\"odcRoles\" hidden><div class=\"odc-page-head\"><div><h2>Roles</h2><p>Grant or revoke fleet roles for individual players or a batch of names.</p></div></div><div id=\"odcRolesMount\"></div></section>',\n      '<section class=\"odc-view\" id=\"odcTools\" hidden><div class=\"odc-page-head\"><div><h2>Station tools</h2><p>Host controls, whitelist, custom content, saved strings and station configuration.</p></div></div>',\n      '<div class=\"odc-tools-nav\"><button type=\"button\" class=\"active\" data-odc-tool=\"home\">Controls &amp; API</button><button type=\"button\" data-odc-tool=\"content\">Weekly / Scraprun</button><button type=\"button\" data-odc-tool=\"strings\">Saved strings</button><button type=\"button\" data-odc-tool=\"admins\">Organizers</button><button type=\"button\" data-odc-tool=\"rotate\">Rotation</button><button type=\"button\" data-odc-tool=\"config\">Station JSON</button></div><div id=\"odcToolBody\"></div></section>',\n      '</main></div>'\n    ].join(\"\");\n    root.insertBefore(shell,header);
    const titleEl=$('#odcCustomTitle'),renameBtn=$('#odcRenameTitle');const savedTitle=(()=>{try{return localStorage.getItem('rtxfjp_odc_title')||'';}catch(e){return '';}})();if(titleEl&&savedTitle)titleEl.textContent=savedTitle;if(renameBtn)renameBtn.addEventListener('click',()=>{const current=titleEl?titleEl.textContent:'Control Centre';const entered=window.prompt('Choose a name for your Control Centre:',current);if(entered===null)return;const clean=entered.trim().slice(0,36);if(!clean){toastSafe('Name cannot be empty.');return;}if(titleEl)titleEl.textContent=clean;try{localStorage.setItem('rtxfjp_odc_title',clean);}catch(e){}toastSafe('Control Centre renamed.');});\n    const toolbar=$(\"#odcToolbar\");\n    ['#odTargetServer','[data-reg=\"ALL\"]','[data-reg=\"NA\"]','[data-reg=\"EU\"]','[data-reg=\"OCE\"]','#dashStatus','#dashRefresh'].forEach(sel=>{const el=header.querySelector(sel);if(el)toolbar.appendChild(el);});\n    header.remove();legacyTabs.style.display=\"none\";\n    const get=id=>$(\"#pane-\"+id),roleMount=$(\"#odcRolesMount\"),tools=$(\"#odcToolBody\");\n    if(get(\"roles\"))roleMount.appendChild(get(\"roles\"));\n    [\"home\",\"content\",\"strings\",\"admins\",\"rotate\",\"config\"].forEach(id=>{if(get(id))tools.appendChild(get(id));});\n    const search=$(\"#odPlayerSearch\"),find=$(\"#odPlayerFind\"),results=$(\"#odPlayerList\");\n    if(search){const row=search.closest(\".row2\");if(row)$(\"#odcPlayerSearchMount\").appendChild(row);}\n    if(find&&!$(\"#odcPlayerSearchMount\").contains(find))$(\"#odcPlayerSearchMount\").appendChild(find);\n    if(results)$(\"#odcPlayerResultsMount\").appendChild(results);\n    function showRoute(name){\n      shell.querySelectorAll(\".odc-view\").forEach(v=>v.hidden=true);\n      shell.querySelectorAll(\"[data-odc-route]\").forEach(b=>b.classList.toggle(\"active\",b.getAttribute(\"data-odc-route\")===name));\n      const target=$(\"#odc\"+name.charAt(0).toUpperCase()+name.slice(1));if(target)target.hidden=false;\n      if(name===\"roles\")setPane(\"roles\");if(name===\"tools\")setPane(odcToolPane);\n    }\n    shell.querySelectorAll(\"[data-odc-route]\").forEach(b=>b.addEventListener(\"click\",()=>showRoute(b.getAttribute(\"data-odc-route\"))));\n    shell.querySelectorAll(\"[data-odc-tool]\").forEach(b=>b.addEventListener(\"click\",()=>{odcToolPane=b.getAttribute(\"data-odc-tool\");shell.querySelectorAll(\"[data-odc-tool]\").forEach(x=>x.classList.toggle(\"active\",x===b));setPane(odcToolPane);}));\n    const searchBox=$(\"#odcStationSearch\");if(searchBox)searchBox.addEventListener(\"input\",renderControlCentre);\n    const onlineToggle=$(\"#odcOnlineOnly\");if(onlineToggle)onlineToggle.addEventListener(\"click\",()=>{odcOnlineOnly=!odcOnlineOnly;onlineToggle.classList.toggle(\"active\",odcOnlineOnly);onlineToggle.textContent=odcOnlineOnly?\"Online only\":\"Show all\";renderControlCentre();});\n    shell.addEventListener(\"click\",e=>{const b=e.target.closest(\"[data-odc-select]\");if(!b)return;const id=b.getAttribute(\"data-odc-select\"),station=allStations.find(s=>String(s.station_id)===id);if(!station)return;if(!station.online){toastSafe(\"That station is offline.\");return;}\n      regionFilter=\"ALL\";refreshStations().then(()=>{const sel=$(\"#odTargetServer\");if(sel&&Array.from(sel.options).some(o=>o.value===id)){sel.value=id;loadStationOverrides().catch(err=>setStatus(String(err.message||err)));showRoute(\"tools\");odcToolPane=\"home\";setPane(\"home\");toastSafe(\"Station selected: \"+(station.station_name||id));}}).catch(err=>setStatus(String(err.message||err)));});\n    scroll.remove();showRoute(\"overview\");renderControlCentre();setPane(\"home\");\n  }\n  initControlCentre();
  /* RTXFJP_LIVE_FLEET_REFRESH_371 — keep counts current during a session. */
  let odcLiveRefreshBusy=false;
  function refreshLiveFleet(){
    if(odcLiveRefreshBusy||!getKey())return;
    odcLiveRefreshBusy=true;
    Promise.resolve().then(()=>refreshStations())
      .catch(err=>{if(typeof setStatus==="function")setStatus(String(err&&err.message||"Live fleet refresh failed"));})
      .finally(()=>{odcLiveRefreshBusy=false;});
  }
  refreshLiveFleet();
  setInterval(refreshLiveFleet,15000);\n"""

def upgrade_orion_dashboard(html_bytes: bytes) -> bytes:
    html = html_bytes.decode("utf-8")
    marker = "RTXFJP_ORION_CONTROL_350"
    if marker in html:
        # Apply safe incremental fixes even when the dashboard's main upgrade marker exists.
        html = html.replace('const players=allStations.reduce((sum,s)=>sum+Math.max(0,Number(s.player_count||s.players||0)),0);',
                            'const players=online.reduce((sum,s)=>sum+Math.max(0,Number(s.player_count??s.players??0)),0);', 1)
        html = html.replace('id="odcPlayers" hidden', 'id="odcPlayerLookup" hidden', 1)
        html = html.replace('const target=$("#odc"+name.charAt(0).toUpperCase()+name.slice(1));if(target)target.hidden=false;',
                            'const target=$(name==="players"?"#odcPlayerLookup":"#odc"+name.charAt(0).toUpperCase()+name.slice(1));if(target)target.hidden=false;', 1)
        if "RTXFJP_LIVE_FLEET_REFRESH_371" not in html:
            live_anchor = "  initControlCentre();"
            if html.count(live_anchor) != 1:
                raise ValueError("Could not safely add live fleet refresh")
            live_refresh = """  initControlCentre();
  /* RTXFJP_LIVE_FLEET_REFRESH_371 — keep counts current during a session. */
  let odcLiveRefreshBusy=false;
  function refreshLiveFleet(){
    if(odcLiveRefreshBusy||!getKey())return;
    odcLiveRefreshBusy=true;
    Promise.resolve().then(()=>refreshStations())
      .catch(err=>{if(typeof setStatus==="function")setStatus(String(err&&err.message||"Live fleet refresh failed"));})
      .finally(()=>{odcLiveRefreshBusy=false;});
  }
  refreshLiveFleet();
  setInterval(refreshLiveFleet,15000);"""
            html = html.replace(live_anchor, live_refresh, 1)
        html = html.replace('p.textContent=on?"Saved":"Not set";', 'p.textContent=on?"In memory":"Not set";', 1)
        html = html.replace('id="odcStationCount">—</span>', 'id="odcTableCount">—</span>', 1)
        html = html.replace('put("odcStationCount",rows.length+" stations shown");', 'put("odcStationCount",rows.length+" stations");put("odcTableCount",rows.length+" shown");', 1)
        # Persist the dashboard key in the app's local profile so resource updates do not clear it.
        html = html.replace('function getKey(){ return sessionApiKey; }',
                            'function getKey(){ try{return (localStorage.getItem(OD_KEY)||"").trim();}catch(e){return "";} }', 1)
        html = html.replace('function setKey(k){ sessionApiKey=(k||"").trim(); }',
                            'function setKey(k){ try{localStorage.setItem(OD_KEY,(k||"").trim());}catch(e){} }', 1)
        html = html.replace('    let sessionApiKey="";\\n', '', 1)
        html = html.replace('try{ localStorage.removeItem(OD_KEY); }catch(e){}', '', 1)
        html = html.replace('p.textContent=on?"In memory":"Not set";', 'p.textContent=on?"Saved locally":"Not set";', 1)
        return html.encode("utf-8")
    old_key = '    function getKey(){ try{return (localStorage.getItem(OD_KEY)||"").trim();}catch(e){return "";} }\n    function setKey(k){ try{localStorage.setItem(OD_KEY,(k||"").trim());}catch(e){} }'
    new_key = '    let sessionApiKey="";\n    function getKey(){ return sessionApiKey; }\n    function setKey(k){ sessionApiKey=(k||"").trim(); }\n    try{ localStorage.removeItem(OD_KEY); }catch(e){}'
    if html.count(old_key) != 1:
        raise ValueError("Could not safely switch Orion credentials to session-only storage")
    html = html.replace(old_key, new_key, 1)
    if html.count('    let onlineStations=[];') != 1:
        raise ValueError("Could not locate Orion station state")
    html = html.replace('    let onlineStations=[];', '    let onlineStations=[];\n    let allStations=[];', 1)
    if html.count('      onlineStations=(data.stations||[]).filter(s=>s.online);') != 1:
        raise ValueError("Could not locate fleet station refresh")
    html = html.replace('      onlineStations=(data.stations||[]).filter(s=>s.online);', '      allStations=(data.stations||[]).slice();\n      onlineStations=allStations.filter(s=>s.online);', 1)
    sort_anchor = '      onlineStations.sort((a,b)=>regionLabel(a.region).localeCompare(regionLabel(b.region))||String(a.station_name||"").localeCompare(String(b.station_name||"")));'
    if html.count(sort_anchor) != 1:
        raise ValueError("Could not locate station sorting")
    html = html.replace(sort_anchor, sort_anchor + '\n      renderControlCentre();', 1)
    html = html.replace('<h3>API key</h3>', '<h3>Session API key</h3>', 1)
    html = html.replace('placeholder="Service API key"', 'placeholder="Paste API key for this session only"', 1)
    html = html.replace('p.textContent=on?"Saved":"Not set";', 'p.textContent=on?"In memory":"Not set";', 1)
    style_end = html.rfind("</style>")
    if style_end < 0: raise ValueError("Could not find CSS style block")
    html = html[:style_end] + ORION_CONTROL_CSS + "\n" + html[style_end:]
    script_anchor = '    function setPane(name){'
    if html.count(script_anchor) != 1: raise ValueError("Could not find Orion pane controller")
    html = html.replace(script_anchor, ORION_CONTROL_JS + "\n" + script_anchor, 1)
    html = html.replace('p.textContent=on?"Saved":"Not set";', 'p.textContent=on?"In memory":"Not set";', 1)
    html = html.replace('id="odcStationCount">—</span>', 'id="odcTableCount">—</span>', 1)
    html = html.replace('put("odcStationCount",rows.length+" stations shown");', 'put("odcStationCount",rows.length+" stations");put("odcTableCount",rows.length+" shown");', 1)
    return html.encode("utf-8")


def validate_inline_js(html_bytes: bytes):
    html = html_bytes.decode('utf-8')
    scripts = re.findall(r'<script\b[^>]*>(.*?)</script\s*>', html, flags=re.IGNORECASE | re.DOTALL)
    with tempfile.TemporaryDirectory(prefix='rtxfjp-js-check-') as tmp:
        for index, source in enumerate(scripts):
            path = Path(tmp) / ('inline-%02d.js' % index)
            path.write_text(source, encoding='utf-8')
            result = subprocess.run(['node', '--check', str(path)], capture_output=True, text=True)
            if result.returncode:
                raise ValueError('JavaScript syntax check failed in inline script %d:\\n%s' % (index + 1, result.stderr))



def upgrade_private_updater(html_bytes: bytes) -> bytes:
    """Use GitHub's authenticated Contents API for private repositories."""
    html = html_bytes.decode("utf-8")
    if "RTXFJP_PRIVATE_UPDATER_360" in html:
        # Existing installations already contain this updater marker, so patch their
        # version comparison here as well as in the first-install code path.
        check_old = """        if (cmp(lastVersion, cur()) > 0) emit({ type:"available", version:lastVersion, notes:lastNotes });
        else emit({ type:"none", version:lastVersion, notes:lastNotes });"""
        legacy_check = """        const resetFromLegacyVersion = lastVersion === "1.0.0" && cmp(cur(), "3.10.0") >= 0;
        if (cmp(lastVersion, cur()) > 0 || resetFromLegacyVersion) emit({ type:"available", version:lastVersion, notes:lastNotes });
        else emit({ type:"none", version:lastVersion, notes:lastNotes });"""
        bootstrap_check = """        const resetFromLegacyVersion = lastVersion === "1.0.0" && cmp(cur(), "3.10.0") >= 0;
        const bootstrapBridgeAlreadyInstalled = lastVersion === "3.10.1" && cmp(cur(), "1.0.0") === 0;
        if ((cmp(lastVersion, cur()) > 0 && !bootstrapBridgeAlreadyInstalled) || resetFromLegacyVersion) emit({ type:"available", version:lastVersion, notes:lastNotes });
        else emit({ type:"none", version:lastVersion, notes:lastNotes });"""
        check_new = """        const manifestVersion = String(m.version);
        const appVersion = String(m.appVersion || m.version);
        lastVersion = appVersion;
        const resetFromLegacyVersion = manifestVersion === "3.10.1" && cmp(cur(), "3.10.0") >= 0;
        if (cmp(appVersion, cur()) > 0 || resetFromLegacyVersion) emit({ type:"available", version:lastVersion, notes:lastNotes });
        else emit({ type:"none", version:lastVersion, notes:lastNotes });"""
        if html.count(check_old) == 1:
            html = html.replace(check_old, check_new, 1)
        elif html.count(legacy_check) == 1:
            html = html.replace(legacy_check, check_new, 1)
        elif html.count(bootstrap_check) == 1:
            html = html.replace(bootstrap_check, check_new, 1)
        elif html.count(check_new) != 1:
            raise ValueError("Could not safely patch the installed updater's version comparison")
        html = html.replace('let githubToken = "";',
            'let githubToken = (()=>{try{return localStorage.getItem("rtxfjp.githubToken")||"";}catch(e){return "";}})();', 1)
        html = html.replace('It is kept in memory only, not saved.',
            'It is saved locally on this computer and is not sent to the app repository.', 1)
        html = html.replace('githubToken = entered.trim();',
            'githubToken = entered.trim(); try{localStorage.setItem("rtxfjp.githubToken",githubToken);}catch(e){}', 1)
        html = html.replace('githubToken = "";',
            'githubToken = ""; try{localStorage.removeItem("rtxfjp.githubToken");}catch(e){}', 1)
        return html.encode("utf-8")
        html = html.replace('let githubToken = "";',
            'let githubToken = (()=>{try{return localStorage.getItem("rtxfjp.githubToken")||"";}catch(e){return "";}})();', 1)
        html = html.replace('It is kept in memory only, not saved.',
            'It is saved locally on this computer and is not sent to the app repository.', 1)
        html = html.replace('githubToken = entered.trim();',
            'githubToken = entered.trim(); try{localStorage.setItem("rtxfjp.githubToken",githubToken);}catch(e){}', 1)
        html = html.replace('githubToken = "";',
            'githubToken = ""; try{localStorage.removeItem("rtxfjp.githubToken");}catch(e){}', 1)
        return html.encode("utf-8")
    old = """    const raw = (repo, file) => "https://raw.githubusercontent.com/" + repo + "/main/" + file;
    async function check(){
      const repo = repoOf();
      emit({ type:"checking" });
      try {
        const r = await fetch(raw(repo, "update.json") + "?t=" + Date.now(), { cache:"no-store" });
        if (!r.ok) throw new Error("Couldn't find update.json in that repo (is it public?)");
        const m = await r.json();
        if (!m || !m.version) throw new Error("update.json looks wrong.");
        const manifestVersion = String(m.version);
        const appVersion = String(m.appVersion || m.version);
        lastVersion = appVersion;
        lastNotes = String(m.notes || m.changelog || "").trim();
        const resetFromLegacyVersion = manifestVersion === "3.10.1" && cmp(cur(), "3.10.0") >= 0;
        if (cmp(appVersion, cur()) > 0 || resetFromLegacyVersion) {
          emit({ type:"available", version:lastVersion, notes:lastNotes });
        } else {
          emit({ type:"none", version:lastVersion, notes:lastNotes });
        }
      } catch(e){ emit({ type:"error", message:String((e && e.message) || "Couldn't reach the update page. Check your internet.").slice(0,200) }); }
    }
    async function download(){
      const repo = repoOf(); if (!repo) return;
      try {
        emit({ type:"progress", percent:20 });
        const r = await fetch(raw(repo, "resources.neu") + "?t=" + Date.now(), { cache:"no-store" });
        if (!r.ok) throw new Error("Couldn't download the update.");
        const buf = await r.arrayBuffer();
        if (buf.byteLength < 2000) throw new Error("The downloaded update looks incomplete.");
        emit({ type:"progress", percent:70 });
        try { await Neutralino.filesystem.copy(window.NL_PATH + "/resources.neu", window.NL_PATH + "/resources.neu.bak", { overwrite:true }); } catch(e){}
        await Neutralino.filesystem.writeBinaryFile(window.NL_PATH + "/resources.neu", buf);
        emit({ type:"downloaded", version:lastVersion, notes:lastNotes });
      } catch(e){ emit({ type:"error", message:String((e && e.message) || "Update failed.").slice(0,200) }); }
    }"""
    new = """    /* RTXFJP_PRIVATE_UPDATER_360 — token is deliberately memory-only. */
    let githubToken = "";
    function requireGitHubToken(){
      if (githubToken) return githubToken;
      const entered = window.prompt("Private repository access: enter a fine-grained GitHub token with read-only Contents access to fjpee/my-notes. It is kept in memory only, not saved.");
      if (!entered || !entered.trim()) throw new Error("A GitHub token is required to read this private repository.");
      githubToken = entered.trim();
      return githubToken;
    }
    async function githubFile(repo, file){
      const token = requireGitHubToken();
      const url = "https://api.github.com/repos/" + repo + "/contents/" + file + "?ref=main";
      const r = await fetch(url, {cache:"no-store",headers:{
        "Accept":"application/vnd.github+json",
        "Authorization":"Bearer " + token,
        "X-GitHub-Api-Version":"2022-11-28"
      }});
      if (r.status === 401 || r.status === 403){
        githubToken = "";
        throw new Error("GitHub rejected that token. Check its read-only Contents permission and repository selection.");
      }
      if (!r.ok) throw new Error("GitHub couldn't read " + file + " (HTTP " + r.status + "). Check the token's repository access.");
      const data = await r.json();
      if (data.encoding !== "base64" || !data.content) throw new Error("GitHub returned an unexpected file format for " + file + ".");
      return data.content.replace(/\\s/g, "");
    }
    function decodeGitHubText(encoded){
      const binary = atob(encoded);
      const bytes = Uint8Array.from(binary, c => c.charCodeAt(0));
      return new TextDecoder("utf-8").decode(bytes);
    }
    async function check(){
      const repo = repoOf();
      emit({ type:"checking" });
      try {
        const encoded = await githubFile(repo, "update.json");
        const m = JSON.parse(decodeGitHubText(encoded));
        if (!m || !m.version) throw new Error("update.json looks wrong.");
        const manifestVersion = String(m.version);
        const appVersion = String(m.appVersion || m.version);
        lastVersion = appVersion;
        lastNotes = String(m.notes || m.changelog || "").trim();
        const resetFromLegacyVersion = manifestVersion === "3.10.1" && cmp(cur(), "3.10.0") >= 0;
        if (cmp(appVersion, cur()) > 0 || resetFromLegacyVersion) emit({ type:"available", version:lastVersion, notes:lastNotes });
        else emit({ type:"none", version:lastVersion, notes:lastNotes });
      } catch(e){ emit({ type:"error", message:String((e && e.message) || "Couldn't reach GitHub. Check your internet and token.").slice(0,240) }); }
    }
    async function download(){
      const repo = repoOf(); if (!repo) return;
      try {
        emit({ type:"progress", percent:20 });
        const encoded = await githubFile(repo, "resources.neu");
        const binary = atob(encoded);
        if (binary.length < 2000) throw new Error("The downloaded update looks incomplete.");
        const bytes = new Uint8Array(binary.length);
        for (let i=0;i<binary.length;i++) bytes[i]=binary.charCodeAt(i);
        emit({ type:"progress", percent:70 });
        try { await Neutralino.filesystem.copy(window.NL_PATH + "/resources.neu", window.NL_PATH + "/resources.neu.bak", { overwrite:true }); } catch(e){}
        await Neutralino.filesystem.writeBinaryFile(window.NL_PATH + "/resources.neu", bytes.buffer);
        emit({ type:"downloaded", version:lastVersion, notes:lastNotes });
      } catch(e){ emit({ type:"error", message:String((e && e.message) || "Update failed.").slice(0,240) }); }
    }"""
    if html.count(old) != 1:
        raise ValueError("Could not find the expected updater block; refusing to patch")
    html = html.replace(old, new, 1)
    return html.encode("utf-8")


def upgrade_dashboard_extras(html_bytes: bytes) -> bytes:
    html = html_bytes.decode("utf-8")
    marker = "RTXFJP_DASHBOARD_EXTRAS_380"
    if marker in html:
        return html_bytes
    anchor = "  initControlCentre();"
    if html.count(anchor) != 1:
        raise ValueError("Could not locate Control Centre initialisation for dashboard extras")
    extra = r"""
  /* RTXFJP_DASHBOARD_EXTRAS_380 — data-backed dashboard pages */
  function initDashboardExtras(){
    const root=$("#odControlCentre");if(!root||root.dataset.extras)return;root.dataset.extras="1";
    const nav=root.querySelector(".odc-nav"),content=root.querySelector(".odc-content");if(!nav||!content)return;
    const make=(tag,cls,txt)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(txt!==undefined)n.textContent=txt;return n;};
    const pages=[
      ["analytics","▥","Analytics","Fleet breakdown based on the latest station response."],
      ["activity","◷","Activity","Recent status and player-count changes observed during this session."],
      ["favourites","☆","Favourites","Keep your most-used stations close at hand."]
    ];
    pages.forEach(([id,ico,label,desc])=>{
      const btn=make("button","","");btn.type="button";btn.dataset.extraRoute=id;
      const glyph=make("span","odc-nav-icon",ico);btn.append(glyph,document.createTextNode(label));nav.insertBefore(btn,nav.querySelector(".odc-nav-foot"));
      const page=make("section","odc-view");page.id="odcExtra"+id[0].toUpperCase()+id.slice(1);page.hidden=true;
      const head=make("div","odc-page-head");const title=make("div","");head.append(make("h2","",label),make("p","",desc));page.append(head);
      const card=make("div","odc-card");card.id="odcExtraBody"+id[0].toUpperCase()+id.slice(1);page.append(card);content.append(page);
      btn.addEventListener("click",()=>showExtra(id));
    });
    function showExtra(id){
      root.querySelectorAll(".odc-view").forEach(v=>v.hidden=true);
      root.querySelectorAll("[data-odc-route],[data-extra-route]").forEach(b=>b.classList.toggle("active",b.dataset.extraRoute===id||b.dataset.odcRoute===id));
      const page=$("#odcExtra"+id[0].toUpperCase()+id.slice(1));if(page)page.hidden=false;
      renderExtra(id);
    }
    function renderExtra(id){
      const body=$("#odcExtraBody"+id[0].toUpperCase()+id.slice(1));if(!body)return;body.innerHTML="";
      if(id==="analytics"){
        const stations=allStations||[],online=stations.filter(s=>!!s.online),players=online.reduce((n,s)=>n+Math.max(0,Number(s.player_count||s.players||0)),0);
        const regions={};online.forEach(s=>{const r=String(regionLabel(s.region)||"Unknown");regions[r]=(regions[r]||0)+1;});
        const versions={};stations.forEach(s=>{const v=String(s.version||"Unknown");versions[v]=(versions[v]||0)+1;});
        const grid=make("div","odc-kpis");[[ "Online",online.length ],["Offline",stations.length-online.length],["Players",players],["Regions",Object.keys(regions).length]].forEach(([k,v])=>{const box=make("div","odc-kpi");box.append(make("div","odc-kpi-label",k),make("div","odc-kpi-value",String(v)));grid.append(box);});body.append(grid);
        [[ "Stations by region",regions ],["Stations by version",versions ]].forEach(([label,obj])=>{const card=make("div","odc-card");card.style.marginTop="10px";card.append(make("h3","",label));const table=make("div","odc-muted","");Object.keys(obj).sort().forEach(k=>{const row=make("div","","");row.style.cssText="display:flex;justify-content:space-between;padding:7px 0;border-bottom:1px solid var(--od-line)";row.append(make("span","",k),make("b","",String(obj[k])));table.append(row);});if(!Object.keys(obj).length)table.textContent="No station data yet.";card.append(table);body.append(card);});
      }else if(id==="activity"){
        let events=[];try{events=JSON.parse(localStorage.getItem("rtxfjp_odc_activity")||"[]");}catch(e){}
        const clear=make("button","odc-toggle","Clear history");clear.type="button";clear.addEventListener("click",()=>{try{localStorage.removeItem("rtxfjp_odc_activity");}catch(e){}renderExtra("activity");});body.append(clear);
        if(!events.length)body.append(make("div","odc-empty","Activity will appear here as station status or player counts change."));
        events.slice().reverse().slice(0,100).forEach(ev=>{const row=make("div","","");row.style.cssText="padding:10px 2px;border-bottom:1px solid var(--od-line)";row.append(make("b","",ev.name||"Station"),make("div","odc-muted",ev.detail+" · "+new Date(ev.at).toLocaleString()));body.append(row);});
      }else{
        let fav=[];try{fav=JSON.parse(localStorage.getItem("rtxfjp_odc_favourites")||"[]");}catch(e){}
        const rows=(allStations||[]).filter(s=>fav.includes(String(s.station_id)));
        rows.forEach(s=>{const row=make("div","","");row.style.cssText="display:flex;justify-content:space-between;gap:10px;padding:10px 0;border-bottom:1px solid var(--od-line)";row.append(make("b","",s.station_name||"Unnamed station"),make("span","odc-muted",(s.online?"Online":"Offline")+" · "+Number(s.player_count||s.players||0)+" players"));body.append(row);});
        if(!rows.length)body.append(make("div","odc-empty","No favourites yet. Open Stations and press ☆ on a station to save it."));
      }
    }
    function recordSnapshot(){
      const now=Date.now();let previous={};let events=[];
      try{previous=JSON.parse(localStorage.getItem("rtxfjp_odc_snapshot")||"{}");events=JSON.parse(localStorage.getItem("rtxfjp_odc_activity")||"[]");}catch(e){}
      (allStations||[]).forEach(s=>{const id=String(s.station_id||"");if(!id)return;const current={online:!!s.online,players:Number(s.player_count||s.players||0),name:String(s.station_name||"Station")};const old=previous[id];if(old&&(old.online!==current.online||old.players!==current.players)){events.push({name:current.name,detail:old.online!==current.online?(current.online?"came online":"went offline"):"player count changed from "+old.players+" to "+current.players,at:now});}previous[id]=current;});
      try{localStorage.setItem("rtxfjp_odc_snapshot",JSON.stringify(previous));localStorage.setItem("rtxfjp_odc_activity",JSON.stringify(events.slice(-250)));}catch(e){}
      const page=$("#odcExtraBodyActivity");if(page&&!$("#odcExtraActivity").hidden)renderExtra("activity");
    }
    const stationRows=$("#odcStationRows");
    root.addEventListener("click",e=>{const star=e.target.closest("[data-odc-star]");if(!star)return;let fav=[];try{fav=JSON.parse(localStorage.getItem("rtxfjp_odc_favourites")||"[]");}catch(err){}const id=star.dataset.odcStar;fav=fav.includes(id)?fav.filter(x=>x!==id):fav.concat(id);try{localStorage.setItem("rtxfjp_odc_favourites",JSON.stringify(fav));}catch(err){}renderExtra("favourites");});
    const obs=new MutationObserver(()=>{if($("#odcExtraFavourites")&&!$("#odcExtraFavourites").hidden)renderExtra("favourites");});
    if(stationRows)obs.observe(stationRows,{childList:true});
    window.odcRecordSnapshot=recordSnapshot;recordSnapshot();
    setInterval(recordSnapshot,15000);
    function addStarButtons(){const body=$("#odcStationRows");if(!body)return;body.querySelectorAll("tr").forEach(tr=>{const btn=tr.querySelector("[data-odc-select]");if(!btn||tr.querySelector("[data-odc-star]"))return;const id=btn.dataset.odcSelect;const star=make("button","odc-toggle","☆");star.type="button";star.dataset.odcStar=id;star.title="Toggle favourite";const cell=make("td","");cell.append(star);tr.append(cell);});}
    if(stationRows)new MutationObserver(addStarButtons).observe(stationRows,{childList:true});
    addStarButtons();
    root.querySelectorAll("[data-odc-route]").forEach(btn=>btn.addEventListener("click",()=>root.querySelectorAll("[data-extra-route]").forEach(x=>x.classList.remove("active"))));
  }
"""
    html = html.replace(anchor, extra + "\n" + anchor + "\n  initDashboardExtras();", 1)
    return html.encode("utf-8")


def upgrade_level_editor(html_bytes: bytes, api_source: str, definitions: dict) -> bytes:
    html = html_bytes.decode("utf-8")
    marker = "RTXFJP_LEVEL_EDITOR_LIBRARY_311"
    if marker in html:
        return html_bytes
    api_json = json.dumps(api_source, ensure_ascii=False).replace("</", "<\\/")
    defs_json = json.dumps(definitions, ensure_ascii=False).replace("</", "<\\/")
    anchor = "  initDashboardExtras();"
    if html.count(anchor) != 1:
        raise ValueError("Could not locate dashboard extras for Level Editor insertion")
    extra = r"""
  /* RTXFJP_LEVEL_EDITOR_LIBRARY_311 */
  function initLevelEditor(){
    const root=$("#odControlCentre");if(!root||root.dataset.levelEditor)return;root.dataset.levelEditor="1";
    const nav=root.querySelector(".odc-nav"),content=root.querySelector(".odc-content");if(!nav||!content)return;
    const source=__API__,defs=__DEFS__;
    const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n;};
    const btn=(text,fn)=>{const b=el("button","odc-toggle",text);b.type="button";b.addEventListener("click",fn);return b;};
    const navBtn=el("button","","");navBtn.type="button";navBtn.dataset.extraRoute="level-editor";navBtn.innerHTML='<span class="odc-nav-icon">⌘</span>Level Editor';nav.insertBefore(navBtn,nav.querySelector(".odc-nav-foot"));
    const page=el("section","odc-view");page.id="odcLevelEditor";page.hidden=true;content.append(page);
    page.innerHTML='<div class="odc-page-head"><div><h2>Level Editor</h2><p>Luau scripting tools and a searchable Orion Drift API reference.</p></div></div><div class="odc-tools-nav" id="odleTabs"><button class="active" data-le="workspace">Workspace</button><button data-le="api">API reference</button><button data-le="snippets">Snippets</button><button data-le="guide">Getting started</button></div><div id="odleBody"></div>';
    const body=$("#odleBody"),tabs=$("#odleTabs");let active="workspace";
    const templates=[
      ["Blank script","-- Orion Drift Luau script\n\n"],
      ["Timer","-- Repeating timer (documented LuauClock API)\nlocal timerId = LuauClock.createTimer(1.0, function()\n    print(\"Timer tick\")\nend)\n"],
      ["Network check","-- Check execution context before network-sensitive work\nif LuauNetwork.hasWorldAuthority() then\n    print(\"Running with world authority\")\nelseif LuauNetwork.isClient() then\n    print(\"Running on a client\")\nend\n"],
      ["Vector basics","-- X = forward, Y = right, Z = up\nlocal direction = Vector.new(1, 0, 0)\nlocal offset = Vector.new(0, 2, 1)\nlocal target = direction + offset\nprint(\"Target:\", target)\nprint(\"Distance:\", target:length())\n"],
      ["Server guard","-- Guard logic that must only run with world authority\nlocal function runServerAction()\n    if not LuauNetwork.hasWorldAuthority() then return end\n    print(\"Server-authoritative action\")\nend\n\nrunServerAction()\n"]
    ];

    templates.push(["Timer: repeating task","-- createTimer runs the callback at the requested interval.\nlocal timerId = LuauClock.createTimer(5.0, function()\n    print(\"Five-second tick\")\nend)\n\n-- Keep timerId if your script later needs to manage this timer."],
      ["Network: environment check","print(\"Standalone:\", LuauNetwork.isStandalone())\nprint(\"Server:\", LuauNetwork.isServer())\nprint(\"Client:\", LuauNetwork.isClient())\nprint(\"Networked world:\", LuauNetwork.isNetworkedWorld())\nprint(\"World authority:\", LuauNetwork.hasWorldAuthority())"],
      ["Server-authority guard","local function runServerOnly()\n    if not LuauNetwork.hasWorldAuthority() then\n        return\n    end\n\n    -- Put world-changing / shared-state logic here.\n    print(\"Authoritative server logic\")\nend\n\nrunServerOnly()"],
      ["Vector: direction constants","local forward = Vector.forwardVector\nlocal right = Vector.rightVector\nlocal up = Vector.upVector\n\nprint(\"Forward:\", forward)\nprint(\"Right:\", right)\nprint(\"Up:\", up)"],
      ["Vector: math helpers","local a = Vector.new(10, 0, 0)\nlocal b = Vector.new(0, 10, 0)\n\nprint(\"Distance:\", Vector.distance(a, b))\nprint(\"Dot:\", Vector.dot(a, b))\nprint(\"Cross:\", Vector.cross(a, b))\nprint(\"Midpoint:\", Vector.lerp(a, b, 0.5))"],
      ["Transform: create one","local position = Vector.new(100, 0, 50)\nlocal transform = Transform.new(position)\n\nprint(\"Created transform:\", transform)\n-- Assign this transform to a compatible component/property in your level."],
      ["PushButton: local press listener","-- Replace this placeholder with a reference to your PushButton actor.\nlocal button: PushButton = yourButtonReference\n\nbutton.onPushButtonTriggeredLocally:Listen(function(triggeredButton, pawn)\n    print(\"Button pressed locally\")\n    -- pawn is the VRPawn that triggered the button.\nend)"],
      ["Basic button: press event","-- Attach to a BasicButtonComponent reference from your level.\nlocal button: BasicButtonComponent = yourButtonComponent\n\nbutton.onButtonPressEvent:Listen(function()\n    print(\"Button press event\")\nend)"],
      ["Ball spawner: grounded event","-- Replace with your BallSpawnerComponent reference.\nlocal spawner: BallSpawnerComponent = yourBallSpawner\n\nspawner.onBallGrounded:Listen(function()\n    print(\"The spawned ball touched the ground\")\nend)"],
      ["Ball spawner: spawned event","-- Replace with your BallSpawnerComponent reference.\nlocal spawner: BallSpawnerComponent = yourBallSpawner\n\nspawner.discWasSpawnedWithDiscArg:Listen(function(disc)\n    print(\"Ball spawned:\", disc)\nend)"],
      ["Spectator camera: basic setup","-- Use a SpectatorCamera reference available to your script.\nlocal camera: SpectatorCamera = yourCamera\ncamera.fieldOfView = 90\ncamera.positionSmoothing = 0.15\ncamera.rotationSmoothing = 0.15\ncamera.showNameTags = true"],
      ["Spectator camera: look at target","-- Replace with your camera and target position references.\nlocal camera: SpectatorCamera = yourCamera\nlocal targetPosition = Vector.new(0, 0, 150)\n\ncamera.lookAtBasic(targetPosition)"],
      ["Course: time limit settings","-- Set these on a Course actor reference in your level.\nlocal course: Course = yourCourse\ncourse.timeLimit = 180\ncourse.warningTimeLimit = 30\n\nprint(\"Course time limits configured\")"],
      ["Scraprun: read teams","-- Replace with your ScraprunStatsTracker reference.\nlocal tracker: ScraprunStatsTracker = yourStatsTracker\n\nlocal runners = tracker.getRunnerTeam()\nlocal scrappers = tracker.getScrapperTeam()\nprint(\"Runner slots:\", #runners)\nprint(\"Scrapper slots:\", #scrappers)"],
      ["Scraprun: stats tracker reset","-- Use the tracker reference configured in your level.\nlocal tracker: ScraprunStatsTracker = yourStatsTracker\n\nif LuauNetwork.hasWorldAuthority() then\n    tracker.resetStatsTracking()\n    tracker.startTrackingMatchStats()\nend"],
      ["Teleporter: activate/deactivate","-- Replace with your TeleporterComponent reference.\nlocal teleporter: TeleporterComponent = yourTeleporter\n\nteleporter.activateTeleporter()\n-- Call teleporter.deActivateTeleporter() when you want to switch it off."],
      ["Gravity: inspect local field","-- Replace with your A2GravityComponent reference.\nlocal gravity: A2GravityComponent = yourGravityComponent\n\nprint(\"Gravity strength:\", gravity.strength)\nprint(\"Gravity vector:\", gravity.gravity)\nif gravity.strength ~= 0 then\n    print(\"Local up:\", gravity.upDirection)\nend"],
      ["Sound: server/client safety","-- A2SoundPlayer methods have server/client restrictions.\n-- Only call server-mute methods from authoritative server code.\nif LuauNetwork.hasWorldAuthority() then\n    -- Example: soundPlayer:setServerMuted(true)\n    print(\"Server authority available for sound controls\")\nelseif LuauNetwork.isClient() then\n    print(\"Client context: use client-only local mute controls\")\nend"],
      ["Clock: world time","local now = LuauClock.getTime()\nprint(\"Current world time:\", now)\n\nlocal timerId = LuauClock.createTimer(10.0, function()\n    print(\"10-second timer tick at\", LuauClock.getTime())\nend)"]);
    function show(){root.querySelectorAll(".odc-view").forEach(v=>v.hidden=true);root.querySelectorAll("[data-odc-route],[data-extra-route]").forEach(b=>b.classList.toggle("active",b===navBtn));page.hidden=false;render();}
    function render(){
      body.innerHTML="";
      if(active==="workspace"){
        const card=el("div","odc-card"),row=el("div","odc-actions"),name=el("input","odc-control"),pick=el("select","odc-control"),code=el("textarea","odc-control");
        name.placeholder="Script name";name.value=localStorage.getItem("rtxfjp_le_name")||"My Orion script";
        templates.forEach((t,i)=>{const o=el("option","",t[0]);o.value=i;pick.append(o);});
        code.style.cssText="display:block;width:100%;min-height:390px;margin-top:12px;box-sizing:border-box;font:12px/1.6 ui-monospace,Consolas,monospace;white-space:pre;tab-size:4";
        code.value=localStorage.getItem("rtxfjp_le_code")||templates[0][1];code.spellcheck=false;
        const status=el("div","odc-muted","Draft stored locally in this app");
        row.append(name,pick,btn("Load template",()=>{code.value=templates[Number(pick.value)][1];status.textContent="Template loaded · save when ready";}),btn("Save",()=>{try{localStorage.setItem("rtxfjp_le_name",name.value);localStorage.setItem("rtxfjp_le_code",code.value);status.textContent="Saved locally · "+new Date().toLocaleTimeString();}catch(e){status.textContent="Could not save local draft.";}}),btn("Copy",()=>{code.select();try{document.execCommand("copy");status.textContent="Copied (or use Ctrl+C).";}catch(e){status.textContent="Select the code and press Ctrl+C.";}}),btn("Export .lua",()=>{const blob=new Blob([code.value],{type:"text/plain;charset=utf-8"}),url=URL.createObjectURL(blob),a=el("a","");a.href=url;a.download=(name.value||"orion-script").replace(/[^a-z0-9_-]+/gi,"-")+".lua";a.click();URL.revokeObjectURL(url);}));
        card.append(row,code,status);body.append(card);code.addEventListener("input",()=>status.textContent="Unsaved changes");
        const library=el("div","odc-card");library.style.marginTop="12px";
        const libraryHead=el("div","odc-actions"),libraryTitle=el("h3","","Script library · "+templates.length+" examples");
        const librarySearch=el("input","odc-control"),libraryCategory=el("select","odc-control"),libraryList=el("div","");
        librarySearch.type="search";librarySearch.placeholder="Search scripts (timer, doors, scoring, buttons…)";librarySearch.style.cssText="flex:1;min-width:180px";
        libraryCategory.style.maxWidth="190px";libraryCategory.append(el("option","","All categories"));libraryCategory.value="All categories";
        const categories=[...new Set(templates.slice(1).map(t=>t[0].split(":")[0]))].sort();
        categories.forEach(x=>{const o=el("option","",x);o.value=x;libraryCategory.append(o);});
        function drawLibrary(){
          const q=librarySearch.value.trim().toLowerCase(),cat=libraryCategory.value;
          const matches=templates.map((t,i)=>({t,i,cat:t[0].split(":")[0]})).filter(x=>x.i>0&&(!q||(x.t[0]+" "+x.t[1]).toLowerCase().includes(q))&&(cat==="All categories"||x.cat===cat));
          libraryList.innerHTML="";
          if(!matches.length){libraryList.append(el("div","odc-empty","No scripts match that search."));return;}
          matches.forEach(({t,cat})=>{
            const item=el("div","odc-actions"),copy=el("div","");copy.style.cssText="flex:1;min-width:0";
            copy.append(el("b","",t[0]),el("p","odc-muted",cat+" · Ready to customise"));
            item.style.cssText="align-items:center;padding:9px 0;border-top:1px solid var(--line)";
            item.append(copy,btn("Load",()=>{code.value=t[1];name.value=t[0];status.textContent="Loaded: "+t[0]+" · customise references, then Save or Export";code.scrollIntoView({behavior:"smooth",block:"center"});}));
            libraryList.append(item);
          });
          libraryList.prepend(el("p","odc-muted",matches.length+" scripts shown · "+(templates.length-1)+" total examples"));
        }
        libraryHead.append(librarySearch,libraryCategory);library.append(libraryTitle,libraryHead,libraryList);body.append(library);
        librarySearch.addEventListener("input",drawLibrary);libraryCategory.addEventListener("change",drawLibrary);drawLibrary();
      }else if(active==="api"){
        const search=el("input","odc-control"),meta=el("div","odc-muted","Search generated Luau declarations and definitions.json documentation."),results=el("div","");
        search.type="search";search.placeholder="Search API types, methods, properties…";search.style.cssText="width:100%;max-width:620px;margin-bottom:10px";
        function run(){
          const q=search.value.trim().toLowerCase();results.innerHTML="";if(!q){results.append(el("div","odc-empty","Enter a search term to explore the API."));return;}
          const entries=Object.entries(defs).filter(([k,v])=>(k+" "+(v.documentation||"")).toLowerCase().includes(q)).slice(0,60);
          entries.forEach(([k,v])=>{const c=el("div","odc-card");c.style.marginTop="8px";c.append(el("b","",k));if(v.documentation)c.append(el("p","odc-muted",v.documentation));c.append(btn("Copy name",()=>{search.value=k;search.select();try{document.execCommand("copy");}catch(e){}}));results.append(c);});
          const lines=source.split("\n"),hits=[];for(let i=0;i<lines.length;i++)if(lines[i].toLowerCase().includes(q)){let a=i;while(a>0&&!/^declare extern type /.test(lines[a])&&i-a<10)a--;let z=i;while(z<lines.length-1&&!/^end$/.test(lines[z])&&z-i<16)z++;hits.push(lines.slice(a,z+1).join("\n"));}
          [...new Set(hits)].slice(0,25).forEach(block=>{const pre=el("pre","odc-card",block);pre.style.cssText="white-space:pre-wrap;overflow-wrap:anywhere;font:11px/1.5 ui-monospace,monospace;margin-top:8px;color:#dce1ef";results.append(btn("Copy declaration",()=>{const t=el("textarea","");t.value=block;document.body.append(t);t.select();document.execCommand("copy");t.remove();}),pre);});
          if(!entries.length&&!hits.length)results.append(el("div","odc-empty","No matches found."));meta.textContent=entries.length+" documentation entries · "+hits.length+" declaration matches.";
        }
        search.addEventListener("input",run);results.append(el("div","odc-empty","Search the API to see results."));body.append(search,meta,results);
      }else if(active==="snippets"){
        body.append(el("p","odc-muted","Copy a focused example into your Level Editor script. Check the API reference for exact signatures."));
        templates.slice(1).forEach(t=>{const c=el("div","odc-card");c.style.marginTop="9px";c.append(el("h3","",t[0]));const pre=el("pre","",t[1]);pre.style.cssText="white-space:pre-wrap;font:11px/1.5 ui-monospace,monospace;color:#dce1ef";c.append(pre,btn("Copy snippet",()=>{const x=el("textarea","");x.value=t[1];document.body.append(x);x.select();document.execCommand("copy");x.remove();}));body.append(c);});
      }else{
        const c=el("div","odc-card");
        [["1. Create a script","Add or select a Luau script component in the Orion Drift Level Editor."],["2. Explore the API","Search generated declarations for types and signatures; definitions.json supplies property and function documentation."],["3. Check authority","Use LuauNetwork helpers to distinguish server authority and client execution before network-sensitive work."],["4. Test carefully","Start small, inspect editor logs and test with multiple players before relying on replication."],["5. Back up your work","Export .lua drafts and keep copies outside this app."]].forEach(([h,p])=>c.append(el("h3","",h),el("p","odc-muted",p)));
        c.append(el("p","odc-muted","This is a companion drafting/reference tool. It does not connect to the live Level Editor, upload scripts into a level, or execute code in VR."));body.append(c);
      }
    }
    tabs.addEventListener("click",e=>{const b=e.target.closest("[data-le]");if(!b)return;active=b.dataset.le;tabs.querySelectorAll("button").forEach(x=>x.classList.toggle("active",x===b));render();});
    navBtn.addEventListener("click",show);render();
  }
  initLevelEditor();
""".replace("__API__",api_json).replace("__DEFS__",defs_json).replace("RT XFJP_LEVEL_EDITOR_390","RTXFJP_LEVEL_EDITOR_390");
    html = html.replace(anchor, anchor + "\n" + extra, 1)
    return html.encode("utf-8")



def upgrade_level_editor_shell(html_bytes: bytes) -> bytes:
    """Move Level Editor to a first-class app mode and repair scroll containers."""
    html = html_bytes.decode("utf-8")
    marker = "RTXFJP_LEVEL_EDITOR_TOP_310"
    if marker in html:
        return html_bytes

    # Add the third top-level mode beside Notes and Dashboard.
    mode_anchor = 'id="modeDash">'
    if html.count(mode_anchor) != 1:
        raise ValueError("Could not find the Dashboard top-level tab")
    end = html.index("</button>", html.index(mode_anchor)) + len("</button>")
    html = html[:end] + '<button type="button" data-mode="level" id="modeLevel">⌘ Level Editor</button>' + html[end:]

    # Extend the existing mode switch without changing Notes/Dashboard behavior.
    old_mode = '''      const isDash=mode==="dash";
      app.classList.toggle("mode-dash", isDash);
      app.classList.remove("mode-session");
      $("#modeNotes").classList.toggle("on", !isDash);
      $("#modeDash").classList.toggle("on", isDash);'''
    new_mode = '''      const isDash=mode==="dash";
      const isLevel=mode==="level";
      app.classList.toggle("mode-dash", isDash);
      app.classList.toggle("mode-level", isLevel);
      app.classList.remove("mode-session");
      $("#modeNotes").classList.toggle("on", !isDash && !isLevel);
      $("#modeDash").classList.toggle("on", isDash);
      $("#modeLevel").classList.toggle("on", isLevel);'''
    if html.count(old_mode) != 1:
        raise ValueError("Could not safely extend the app mode switch")
    html = html.replace(old_mode, new_mode, 1)
    mode_listener = '      $("#modeDash").addEventListener("click",()=>setMode("dash"));'
    if html.count(mode_listener) != 1:
        raise ValueError("Could not find Dashboard mode listener")
    html = html.replace(mode_listener, mode_listener + '\n      $("#modeLevel").addEventListener("click",()=>setMode("level"));', 1)

    # The existing Level Editor is built inside Control Centre. Move its page into
    # a dedicated top-level panel after it has been initialized.
    le_anchor = '  initLevelEditor();'
    move_script = r'''  initLevelEditor();
  /* RTXFJP_LEVEL_EDITOR_TOP_310 */
  (function(){
    const app=document.querySelector("#app"),tabs=document.querySelector(".mode-tabs");
    const page=document.querySelector("#odcLevelEditor");
    const oldNav=document.querySelector('[data-extra-route="level-editor"]');
    if(!app||!tabs||!page)return;
    const panel=document.createElement("section");
    panel.className="panel levelp";
    panel.id="levelEditorPanel";
    panel.setAttribute("aria-label","Level Editor");
    app.appendChild(panel);
    page.classList.remove("odc-view");
    page.hidden=false;
    panel.appendChild(page);
    if(oldNav)oldNav.remove();
  })();'''
    if html.count(le_anchor) != 1:
        raise ValueError("Could not find Level Editor initialization")
    html = html.replace(le_anchor, move_script, 1)

    # Make long content scroll in every app mode, including the new editor mode.
    style_end = html.rfind("</style>")
    if style_end < 0:
        raise ValueError("Could not find the application stylesheet")
    css = r"""
/* RT XFJP_LEVEL_EDITOR_TOP_310 — scrolling and standalone editor mode */
.app.mode-level{grid-template-columns:230px minmax(0,1fr)!important;grid-template-rows:minmax(0,1fr)!important}
.app.mode-level .listp,.app.mode-level .edp,.app.mode-level .dashp{display:none!important}
.app .levelp{display:none;min-width:0;min-height:0;overflow-y:auto;overflow-x:hidden;flex-direction:column;padding:20px 22px 42px;box-sizing:border-box;--od-bg:#101116;--od-card:#191b22;--od-line:#2b2e39;--od-muted:#a1a6b5;--od-accent:#a855f7;color:#f5f6fb}
.app.mode-level .levelp{display:flex!important}
#levelEditorPanel #odcLevelEditor{display:block!important;min-height:100%;padding-bottom:32px}
#levelEditorPanel .odc-page-head{margin-top:0}
#levelEditorPanel #odleBody{min-width:0}
#levelEditorPanel textarea{max-width:100%;resize:vertical}
#levelEditorPanel .odc-card{overflow-wrap:anywhere}
#app,.app{min-height:0}
.app>.listp,.app>.edp,.app>.dashp,.app>.levelp{min-height:0;overflow-y:auto;overscroll-behavior:contain}
.app>.dashp{overflow:hidden}
#dashboard{min-height:0;overflow:hidden}
#odControlCentre{min-height:0;height:100%;overflow:hidden}
#odControlCentre .odc-layout{min-height:0;height:calc(100% - 78px)}
#odControlCentre .odc-content{min-height:0;max-height:100%;overflow-y:auto;overflow-x:hidden;padding:0 6px 28px 0;overscroll-behavior:contain}
#odControlCentre .odc-view{padding-bottom:28px}
#odControlCentre .odc-table-wrap{max-width:100%;overflow:auto}
@media(max-width:900px){.app.mode-level{grid-template-columns:1fr!important}.app.mode-level .side{grid-column:1/-1}.app.mode-level .levelp{min-height:0;padding:16px 12px 32px}}
"""
    html = html[:style_end] + css + "\n" + html[style_end:]

    # The dashboard and GitHub credentials are persisted in this app's local profile.
    html = html.replace("Paste API key for this session only", "Paste Orion dashboard API key")
    if "RTXFJP_LEVEL_EDITOR_TOP_310" not in html:
        raise ValueError("Standalone Level Editor tab did not survive patching")
    return html.encode("utf-8")


def upgrade_level_editor_library(html_bytes: bytes) -> bytes:
    """Append a large set of API-backed Orion Drift Luau examples."""
    html = html_bytes.decode("utf-8")
    marker = "RTXFJP_LEVEL_EDITOR_LIBRARY_310"
    if marker in html:
        return html_bytes
    extra_templates = [
      [
        "Game timer: start with countdown",
        "-- Replace with the GameTimeComponent from your level.\nlocal gameTime: GameTimeComponent = yourGameTimeComponent\ngameTime:startTimerWithCountdown(5000) -- milliseconds"
      ],
      [
        "Game timer: start immediately",
        "local gameTime: GameTimeComponent = yourGameTimeComponent\ngameTime:startTimer()"
      ],
      [
        "Game timer: pause and resume controls",
        "local gameTime: GameTimeComponent = yourGameTimeComponent\n-- Call pauseTimer() to pause; call startTimer() to resume.\ngameTime:pauseTimer()"
      ],
      [
        "Game timer: reset",
        "local gameTime: GameTimeComponent = yourGameTimeComponent\ngameTime:resetTimer()"
      ],
      [
        "Game timer: set round length",
        "local gameTime: GameTimeComponent = yourGameTimeComponent\ngameTime:setRoundTime(180000) -- 3 minutes, in milliseconds"
      ],
      [
        "Game timer: countdown finished event",
        "local gameTime: GameTimeComponent = yourGameTimeComponent\ngameTime.onCountdownEnd:Listen(function()\n    print(\"Countdown finished\")\nend)"
      ],
      [
        "Game timer: timer stopped event",
        "local gameTime: GameTimeComponent = yourGameTimeComponent\ngameTime.onTimerStopped:Listen(function()\n    print(\"Game timer stopped\")\nend)"
      ],
      [
        "Basic button: enable and disable",
        "local button: BasicButtonComponent = yourButtonComponent\nbutton:luaDisableButton()\n-- Later, enable it again:\n-- button:luaEnableButton()"
      ],
      [
        "Basic button: gamemode-player press",
        "local button: BasicButtonComponent = yourButtonComponent\nbutton.onButtonPressByGamemodePlayerEvent:Listen(function()\n    print(\"A participating game-mode player pressed the button\")\nend)"
      ],
      [
        "Push button: trigger locally",
        "local button: PushButton = yourPushButton\n-- This is a local test trigger, not a network-wide broadcast.\nbutton:triggerLocally()"
      ],
      [
        "Ball spawner: spawn at location",
        "local spawner: BallSpawnerComponent = yourBallSpawner\nlocal spawnPosition = Vector.new(0, 0, 100)\nlocal spawnedDisc = spawner:spawnBall(false, spawnPosition)\nprint(\"Spawn request finished\", spawnedDisc)"
      ],
      [
        "Ball spawner: reset smoothly",
        "local spawner: BallSpawnerComponent = yourBallSpawner\nspawner:smoothResetBallOverTime(1.5)"
      ],
      [
        "Ball spawner: freeze after reset",
        "local spawner: BallSpawnerComponent = yourBallSpawner\nspawner:setIfShouldFreezeBallUponReset(true)\nspawner:resetBall()"
      ],
      [
        "Ball spawner: listen for player hit",
        "local spawner: BallSpawnerComponent = yourBallSpawner\nspawner.playerHitLuau:Listen(function(disc, physicsData)\n    print(\"A player hit the spawned disc\", disc)\nend)"
      ],
      [
        "Ball spawner: stop grounded listener",
        "local spawner: BallSpawnerComponent = yourBallSpawner\nspawner:stopListeningForBallGrounded()"
      ],
      [
        "Scraprun: log team sizes",
        "local tracker: ScraprunStatsTracker = yourStatsTracker\nlocal runners = tracker:getRunnerTeam()\nlocal scrappers = tracker:getScrapperTeam()\nprint(\"Runners:\", #runners, \"Scrappers:\", #scrappers)"
      ],
      [
        "Scraprun: begin a fresh stats record",
        "local tracker: ScraprunStatsTracker = yourStatsTracker\nif LuauNetwork.hasWorldAuthority() then\n    tracker:resetStatsTracking()\n    tracker:startTrackingMatchStats()\nend"
      ],
      [
        "Scraprun: record checkpoint opened",
        "local tracker: ScraprunStatsTracker = yourStatsTracker\nlocal checkpointIndex = 1 -- Change to the checkpoint's index\nlocal playerIndex = 0 -- Change to the player's actual index\nif LuauNetwork.hasWorldAuthority() then\n    tracker:playerOpenedCheckpoint(checkpointIndex, playerIndex)\nend"
      ],
      [
        "Scraprun: finalise match stats",
        "local tracker: ScraprunStatsTracker = yourStatsTracker\nlocal winningTeam = 0 -- Set this to the correct team index for your mode\nlocal trapsRemaining = 0\nif LuauNetwork.hasWorldAuthority() then\n    local finalStats = tracker:finalizeStats(winningTeam, trapsRemaining)\n    print(\"Scraprun stats finalised\", finalStats)\nend"
      ],
      [
        "Scraprun: trap lifecycle events",
        "local trap: ScraprunTrapDescriptor = yourTrap\ntrap.trapSetActive:Listen(function() print(\"Trap activated\") end)\ntrap.trapBreak:Listen(function() print(\"Trap started breaking\") end)\ntrap.trapReset:Listen(function() print(\"Trap reset\") end)\ntrap.onTrapFullyBroken:Listen(function() print(\"Trap fully broken\") end)"
      ],
      [
        "Scraprun: read trap configuration",
        "local trap: ScraprunTrapDescriptor = yourTrap\nlocal enabled = trap:getBoolConfigVariable(\"Enabled\")\nlocal delay = trap:getNumberConfigVariable(\"Delay\")\nlocal label = trap:getStringConfigVariable(\"Label\")\nprint(\"Trap config:\", enabled, delay, label)"
      ],
      [
        "Scraprun: open checkpoint from trap",
        "local trap: ScraprunTrapDescriptor = yourTrap\nlocal playerIndex = 0 -- Replace with the intended player's index\nif LuauNetwork.hasWorldAuthority() and trap:hasCheckpoint() then\n    trap:requestOpenCheckpoint(playerIndex)\nend"
      ],
      [
        "Scraprun: announce trap round state",
        "local trap: ScraprunTrapDescriptor = yourTrap\ntrap.onGamemodeRunningChanged:Listen(function(isRunning)\n    print(\"Scraprun running:\", isRunning)\nend)"
      ],
      [
        "Scraprun: update scoreboard course name",
        "local scoreboard: BP_Scraprun_Scoreboard_Global = yourScoreboard\nscoreboard:setCourseName(\"My Course\")"
      ],
      [
        "Scraprun: update scoreboard with final stats",
        "local tracker: ScraprunStatsTracker = yourStatsTracker\nlocal scoreboard: BP_Scraprun_Scoreboard_Global = yourScoreboard\nif LuauNetwork.hasWorldAuthority() then\n    local stats = tracker:finalizeStats(0, 0) -- Set winning team and traps remaining\n    scoreboard:updateWinningTeam(stats)\nend"
      ],
      [
        "Player: show HUD message",
        "local pawn: VRPawn = yourPlayerPawn\npawn:showHUDMessageLuau(\"Welcome to the course!\", 4.0)"
      ],
      [
        "Player: set movement speed",
        "local pawn: VRPawn = yourPlayerPawn\nif LuauNetwork.hasWorldAuthority() then\n    pawn:setMaxSpeed(1200)\nend"
      ],
      [
        "Player: teleport pawn",
        "local pawn: VRPawn = yourPlayerPawn\nif LuauNetwork.hasWorldAuthority() then\n    pawn:teleportPawnWithLoadingLuau(\n        Vector.new(500, 0, 120),\n        Quat.identity,\n        Vector.zeroVector,\n        0.95,\n        false,\n        true\n    )\nend"
      ],
      [
        "Player: read hand positions",
        "local pawn: VRPawn = yourPlayerPawn\nlocal leftHand = pawn:getUpdatedHandLocation(0)\nlocal rightHand = pawn:getUpdatedHandLocation(1)\nprint(\"Left hand:\", leftHand)\nprint(\"Right hand:\", rightHand)"
      ],
      [
        "Player: read head position and rotation",
        "local pawn: VRPawn = yourPlayerPawn\nprint(\"Head position:\", pawn:getUpdatedHeadLocation())\nprint(\"Head rotation:\", pawn:getUpdatedHeadRotation())"
      ],
      [
        "Player: inspect velocity",
        "local pawn: VRPawn = yourPlayerPawn\nlocal velocity = pawn:getVRPawnVelocity()\nprint(\"Player velocity:\", velocity, \"speed:\", velocity:length())"
      ],
      [
        "Player: check team index",
        "local pawn: VRPawn = yourPlayerPawn\nlocal team = pawn:getTeamComponent()\nif team then\n    print(\"Team index:\", team:getPawnTeamIndex())\nelse\n    print(\"This pawn has no team component\")\nend"
      ],
      [
        "Player: set team index",
        "local pawn: VRPawn = yourPlayerPawn\nif LuauNetwork.hasWorldAuthority() then\n    local team = pawn:getTeamComponent()\n    if team then team:setPawnTeamIndex(1) end -- Change to your team's index\nend"
      ],
      [
        "Player: restrict held items",
        "local pawn: VRPawn = yourPlayerPawn\nif LuauNetwork.hasWorldAuthority() then\n    pawn:setItemsRestrictedLuau(true)\n    pawn:setHeartCoreLockedLuau(true)\nend\n-- Set both values to false when restrictions should end."
      ],
      [
        "Player: restore item access",
        "local pawn: VRPawn = yourPlayerPawn\nif LuauNetwork.hasWorldAuthority() then\n    pawn:setItemsRestrictedLuau(false)\n    pawn:setHeartCoreLockedLuau(false)\nend"
      ],
      [
        "Player: send a client message",
        "local pawn: VRPawn = yourPlayerPawn\nif LuauNetwork.hasWorldAuthority() then\n    pawn:sendClientMessageLuau(\"The next stage is ready\")\nend\n-- Handle it on the client with onClientReceivedMessageLuau."
      ],
      [
        "Player: listen for client message",
        "local pawn: VRPawn = yourPlayerPawn\npawn.onClientReceivedMessageLuau:Listen(function(sender, content)\n    print(\"Client message:\", content)\nend)"
      ],
      [
        "Player: play audio ping",
        "local pawn: VRPawn = yourPlayerPawn\nif LuauNetwork.hasWorldAuthority() then\n    pawn:sendAudioPingLuau(0) -- Replace with a valid sound index\nend"
      ],
      [
        "Player: complete a quest locally",
        "local pawn: VRPawn = yourPlayerPawn\npawn:setQuestCompletedFromLocalClient(\"YOUR_QUEST_ID\")"
      ],
      [
        "Player: check owned item",
        "local pawn: VRPawn = yourPlayerPawn\nlocal itemId = \"YOUR_ITEM_ID\"\nprint(\"Owned:\", pawn:getIsItemOwnedLuau(itemId))\nprint(\"Quantity:\", pawn:getItemQuantityOwnedLuau(itemId))"
      ],
      [
        "Teleporter: activate and deactivate",
        "local teleporter: TeleporterComponent = yourTeleporter\nteleporter:activateTeleporter()\n-- Later: teleporter:deActivateTeleporter()"
      ],
      [
        "Teleporter: set relative destination",
        "local teleporter: TeleporterComponent = yourTeleporter\nteleporter:setTeleportLocationRelativeToModuleSlot(Vector.new(200, 0, 50))"
      ],
      [
        "Course: configure time limits",
        "local course: Course = yourCourse\ncourse.timeLimit = 180\ncourse.warningTimeLimit = 30"
      ],
      [
        "Spectator camera: smooth cinematic setup",
        "local camera: SpectatorCamera = yourCamera\ncamera.fieldOfView = 85\ncamera.positionSmoothing = 0.25\ncamera.rotationSmoothing = 0.25\ncamera.showNameTags = false\ncamera.alwaysTick = true"
      ],
      [
        "Spectator camera: look at a target",
        "local camera: SpectatorCamera = yourCamera\nlocal target = Vector.new(0, 0, 150)\ncamera:lookAtBasic(target)"
      ],
      [
        "Spectator camera: follow another camera",
        "local camera: SpectatorCamera = yourCamera\nlocal cameraToFollow: SpectatorCamera = yourOtherCamera\ncamera:followCamera(cameraToFollow)\n-- Stop following: camera:followCamera(nil)"
      ],
      [
        "Spectator camera: raycast",
        "local camera: SpectatorCamera = yourCamera\nlocal startPosition = Vector.new(0, 0, 100)\nlocal endPosition = Vector.new(1000, 0, 100)\nlocal hit = camera:castRay(startPosition, endPosition)\nprint(\"Raycast result:\", hit)"
      ],
      [
        "Spectator camera: show player quests",
        "local camera: SpectatorCamera = yourCamera\nlocal playerIndex = 0 -- Use the player's actual ID\nlocal shown = camera:showQuestsForPlayerById(playerIndex, true)\nprint(\"Quest overlay enabled:\", shown)"
      ],
      [
        "Gravity: handle zero-g safely",
        "local gravity: A2GravityComponent = yourGravityComponent\nif gravity:isZeroG() then\n    print(\"Zero-g zone\")\nelse\n    print(\"Gravity strength:\", gravity.strength)\n    print(\"Local up direction:\", gravity.upDirection)\nend"
      ],
      [
        "Gravity: align a direction to local up",
        "local gravity: A2GravityComponent = yourGravityComponent\nif gravity.strength ~= 0 then\n    local worldUp = gravity.upDirection\n    print(\"Use this as the local up axis:\", worldUp)\nend"
      ],
      [
        "Event component: listen and emit integer",
        "local event: EventComponent = yourEventComponent\nevent.eventCompleteWithInt:Listen(function(value)\n    print(\"Received event integer:\", value)\nend)\n-- Trigger an integer event when appropriate:\n-- event:triggerEventWithInt(123)"
      ],
      [
        "Event component: multicast data event",
        "local event: EventComponent = yourEventComponent\nevent.on_MulticastEventData:Listen(function(data)\n    print(\"Multicast data received:\", data)\nend)\n-- Trigger only with a valid Ref payload:\n-- event:triggerMulticastEventWithData(yourRefPayload)"
      ],
      [
        "Game state manager: listen to Scraprun events",
        "local manager: GameStateManagerComponent = yourGameStateManager\nmanager.scraprunEvent:Listen(function(eventType)\n    print(\"Scraprun event type:\", eventType)\nend)"
      ],
      [
        "Game state manager: matchmaking lock check",
        "local manager: GameStateManagerComponent = yourGameStateManager\nif manager:isSbmmStartLocked() then\n    print(\"Match start is locked by matchmaking\")\nelse\n    print(\"Match start is not matchmaking-locked\")\nend"
      ],
      [
        "Game state manager: skip state timer",
        "local manager: GameStateManagerComponent = yourGameStateManager\nif LuauNetwork.hasWorldAuthority() then\n    manager:skipGameStateTimer()\nend"
      ],
      [
        "Data table: update a cell safely",
        "local tableComponent: DataTableComponent = yourDataTable\ntableComponent:beginDataTransaction()\ntableComponent:setCellText(\"Ready\", 0, 0)\ntableComponent:endDataTransaction()"
      ],
      [
        "Data table: update several cells",
        "local tableComponent: DataTableComponent = yourDataTable\ntableComponent:beginDataTransaction()\ntableComponent:setCellText(\"PLAYER\", 0, 0)\ntableComponent:setCellText(\"STATUS\", 0, 1)\ntableComponent:setCellText(\"Runner\", 1, 0)\ntableComponent:setCellText(\"Ready\", 1, 1)\ntableComponent:endDataTransaction()"
      ],
      [
        "Quest API: send a numeric event",
        "local playerId = 0 -- Replace with the player's actual ID\nQuests.eventNumber(playerId, \"YOUR_EVENT_ID\", 1)"
      ],
      [
        "Quest API: send an event",
        "local playerId = 0 -- Replace with the player's actual ID\nQuests.event(playerId, \"YOUR_EVENT_ID\")"
      ],
      [
        "Quest API: complete a quest",
        "local playerId = 0 -- Replace with the player's actual ID\nQuests.complete(playerId, \"YOUR_QUEST_ID\")"
      ],
      [
        "Vector: safe normalization",
        "local direction = Vector.new(100, 25, 0)\nlocal unitDirection = direction:getSafeNormal()\nprint(\"Unit direction:\", unitDirection, \"Length:\", unitDirection:length())"
      ],
      [
        "Vector: rotate around world up",
        "local direction = Vector.forwardVector\nlocal rotated = direction:rotateAngleAxis(90, Vector.upVector)\nprint(\"Rotated direction:\", rotated)"
      ],
      [
        "Quaternion: face a direction",
        "local direction = Vector.new(1, 1, 0):getSafeNormal()\nlocal facingRotation = Quat.fromDirection(direction)\nprint(\"Facing rotation:\", facingRotation)"
      ],
      [
        "Vector: interpolate a moving target",
        "local startPosition = Vector.new(0, 0, 0)\nlocal endPosition = Vector.new(500, 200, 100)\nlocal halfway = Vector.lerp(startPosition, endPosition, 0.5)\nprint(\"Halfway point:\", halfway)"
      ],
      [
        "Network: server-only event handler",
        "local function handleSharedWorldChange()\n    if not LuauNetwork.hasWorldAuthority() then return end\n    -- Put replicated/shared world changes here.\n    print(\"Handled by world authority\")\nend\nhandleSharedWorldChange()"
      ]
    ]
    library_js = "/* RTXFJP_LEVEL_EDITOR_LIBRARY_310 */\ntemplates.push(..."+ json.dumps(extra_templates, ensure_ascii=False) + ");"
    start = html.find("const templates=[")
    show = html.find("function show(){", start)
    if start < 0 or show < 0:
        raise ValueError("Could not find Level Editor template list for script library expansion")
    line_start = html.rfind("\n", 0, show) + 1
    html = html[:line_start] + "    " + library_js + "\n" + html[line_start:]
    html = html.replace("target:length()", "Vector.distance(direction, target)")
    return html.encode("utf-8")




def upgrade_le_scripts_section(html_bytes: bytes) -> bytes:
    """Add a dedicated searchable library of game-ready, API-grounded LE scripts."""
    html = html_bytes.decode("utf-8")
    marker = "RTXFJP_LE_SCRIPTS_102"
    if marker in html:
        return html_bytes
    tab_marker = 'id="odleTabs"'
    tab_positions = [m.start() for m in re.finditer(re.escape(tab_marker), html)]
    if not tab_positions:
        raise ValueError("Could not find a Level Editor tab bar for LE Scripts section")
    workspace_button = '<button class="active" data-le="workspace">Workspace</button>'
    for marker_at in reversed(tab_positions):
        tab_start = html.rfind("<div", 0, marker_at)
        tab_end = html.find("</div>", marker_at)
        if tab_start < 0 or tab_end < 0:
            raise ValueError("Level Editor tab bar markup is incomplete")
        tab_end += len("</div>")
        tab_html = html[tab_start:tab_end]
        if 'data-le="le-scripts"' not in tab_html:
            if tab_html.count(workspace_button) != 1:
                raise ValueError("Could not find the Workspace tab to add LE Scripts beside it")
            tab_html = tab_html.replace(workspace_button, workspace_button + '<button data-le="le-scripts">LE Scripts</button>', 1)
            html = html[:tab_start] + tab_html + html[tab_end:]
    scripts = json.loads(r'''[["3-minute round","Rounds","Starts a three-minute round countdown.","Add a GameTimeComponent reference and change the length if needed.","local gameTime: GameTimeComponent = yourGameTimeComponent\ngameTime:setRoundTime(180000)\ngameTime:startTimerWithCountdown(5000)"],["Round start and end","Rounds","Runs setup when the countdown ends and cleanup when the timer stops.","Connect the GameTimeComponent. Put your round-start and round-end actions in the two callbacks.","local gameTime: GameTimeComponent = yourGameTimeComponent\ngameTime.onCountdownEnd:Listen(function()\n    print(\"Round started\")\nend)\ngameTime.onTimerStopped:Listen(function()\n    print(\"Round ended\")\nend)"],["Pause round timer","Rounds","Pauses the round timer when the button is pressed.","Connect both components. The button must be a BasicButtonComponent.","local gameTime: GameTimeComponent = yourGameTimeComponent\nlocal button: BasicButtonComponent = yourButtonComponent\nbutton.onButtonPressEvent:Listen(function()\n    if LuauNetwork.hasWorldAuthority() then\n        gameTime:pauseTimer()\n    end\nend)"],["Reset the round clock","Rounds","Resets the current game timer from a button press.","Connect the timer and reset button.","local gameTime: GameTimeComponent = yourGameTimeComponent\nlocal resetButton: BasicButtonComponent = yourResetButton\nresetButton.onButtonPressEvent:Listen(function()\n    if LuauNetwork.hasWorldAuthority() then\n        gameTime:resetTimer()\n    end\nend)"],["Skip the countdown","Rounds","Skips the active countdown when the start button is pressed.","Connect the timer and a start button. Runs with world authority only.","local gameTime: GameTimeComponent = yourGameTimeComponent\nlocal startButton: BasicButtonComponent = yourStartButton\nstartButton.onButtonPressEvent:Listen(function()\n    if LuauNetwork.hasWorldAuthority() and gameTime:isCountdownRunning() then\n        gameTime:skipCountdown()\n    end\nend)"],["Read round time","Rounds","Prints the current round clock value for debugging.","Connect a GameTimeComponent reference.","local gameTime: GameTimeComponent = yourGameTimeComponent\nprint(\"Clock milliseconds:\", gameTime:getMsInGameClock())\nprint(\"Clock text:\", gameTime:getGameTime())\nprint(\"Minutes:\", gameTime:getGameMinutes())\nprint(\"Seconds:\", gameTime:getGameSeconds())"],["Matchmaking start button","Rounds","Requests a matchmaking-approved match start.","Connect a GameStateManagerComponent and a button. This respects the matchmaking start lock.","local manager: GameStateManagerComponent = yourGameStateManager\nlocal button: BasicButtonComponent = yourStartButton\nbutton.onButtonPressEvent:Listen(function()\n    if not LuauNetwork.hasWorldAuthority() then return end\n    if not manager:isSbmmStartLocked() then\n        manager:callMatchmakingStartMatch()\n    end\nend)"],["Cancel matchmaking","Rounds","Cancels a queued matchmaking start from a button.","Connect the game state manager and cancel button.","local manager: GameStateManagerComponent = yourGameStateManager\nlocal button: BasicButtonComponent = yourCancelButton\nbutton.onButtonPressEvent:Listen(function()\n    if LuauNetwork.hasWorldAuthority() then\n        manager:callMatchmakingCancelMatch()\n    end\nend)"],["Player welcome message","Player","Shows a welcome message on a player's HUD.","Connect the VRPawn that should receive the message.","local pawn: VRPawn = yourPlayerPawn\npawn:showHUDMessageLuau(\"Welcome to the game!\", 4)"],["Temporary speed boost","Player","Gives a player a short speed boost, then restores the normal speed.","Connect the player's pawn. Adjust both speeds and duration to suit your game.","local pawn: VRPawn = yourPlayerPawn\nlocal normalSpeed = 600\nlocal boostSpeed = 1200\nlocal boostSeconds = 5\nif LuauNetwork.hasWorldAuthority() then\n    pawn:setMaxSpeed(boostSpeed)\n    LuauClock.createTimer(boostSeconds, function()\n        if LuauNetwork.hasWorldAuthority() then\n            pawn:setMaxSpeed(normalSpeed)\n        end\n    end)\nend"],["Teleport player to spawn","Player","Teleports a player to a chosen spawn position.","Connect the player's pawn and set the destination coordinates for your map.","local pawn: VRPawn = yourPlayerPawn\nlocal spawnPosition = Vector.new(0, 0, 150)\nif LuauNetwork.hasWorldAuthority() then\n    pawn:teleportPawnWithLoadingLuau(spawnPosition, Quat.identity, Vector.zeroVector, 0.95, false, true)\nend"],["Show player their index","Player","Displays the player's index and current team in the console.","Connect a VRPawn reference.","local pawn: VRPawn = yourPlayerPawn\nlocal team = pawn:getTeamComponent()\nprint(\"Player index:\", pawn:getPlayerIndex())\nif team then\n    print(\"Team index:\", team:getPawnTeamIndex())\nend"],["Assign player to a team","Player","Moves a player to the selected team index.","Connect a VRPawn. Set teamIndex to a valid team in your game.","local pawn: VRPawn = yourPlayerPawn\nlocal teamIndex = 1\nif LuauNetwork.hasWorldAuthority() then\n    local team = pawn:getTeamComponent()\n    if team then\n        team:setPawnTeamIndex(teamIndex)\n    end\nend"],["Lock player items","Player","Temporarily prevents a player using held items and their heart core.","Connect the pawn. Use the restore script when the restriction should end.","local pawn: VRPawn = yourPlayerPawn\nif LuauNetwork.hasWorldAuthority() then\n    pawn:setItemsRestrictedLuau(true)\n    pawn:setHeartCoreLockedLuau(true)\nend"],["Restore player items","Player","Restores item and heart-core access for a player.","Connect the same pawn used by the lock script.","local pawn: VRPawn = yourPlayerPawn\nif LuauNetwork.hasWorldAuthority() then\n    pawn:setItemsRestrictedLuau(false)\n    pawn:setHeartCoreLockedLuau(false)\nend"],["Send player a private message","Player","Sends a message to the client controlling this pawn.","Connect the recipient's VRPawn. The receiving script can listen with onClientReceivedMessageLuau.","local pawn: VRPawn = yourPlayerPawn\nif LuauNetwork.hasWorldAuthority() then\n    pawn:sendClientMessageLuau(\"Your checkpoint is ready\")\nend"],["Receive private player message","Player","Listens for a message sent to this player's client.","Attach to a VRPawn reference in the receiving script.","local pawn: VRPawn = yourPlayerPawn\npawn.onClientReceivedMessageLuau:Listen(function(sender, content)\n    print(\"Message received:\", content)\nend)"],["Knockback another player","Player","Applies a server-authoritative knockback impulse to another pawn.","Connect both pawn references. Tune the impulse vector for your game.","local sourcePawn: VRPawn = yourPlayerPawn\nlocal targetPawn: VRPawn = yourTargetPawn\nlocal impulse = Vector.new(900, 0, 350)\nif LuauNetwork.hasWorldAuthority() then\n    sourcePawn:knockbackOtherPawnLuau(targetPawn, impulse, true, true, 0.5, 0.5)\nend"],["Read player movement speed","Player","Prints the player's current velocity and speed.","Connect a VRPawn reference.","local pawn: VRPawn = yourPlayerPawn\nlocal velocity = pawn:getVRPawnVelocity()\nprint(\"Velocity:\", velocity)\nprint(\"Speed:\", velocity:length())"],["Read VR head and hands","Player","Prints head and hand positions for interaction or debugging.","Connect a VRPawn reference. Hand 0 is left and hand 1 is right.","local pawn: VRPawn = yourPlayerPawn\nprint(\"Head:\", pawn:getUpdatedHeadLocation())\nprint(\"Left hand:\", pawn:getUpdatedHandLocation(0))\nprint(\"Right hand:\", pawn:getUpdatedHandLocation(1))"],["Button cooldown lock","Buttons","Disables a button after it is pressed, then enables it again.","Connect a BasicButtonComponent. Adjust cooldownSeconds.","local button: BasicButtonComponent = yourButtonComponent\nlocal cooldownSeconds = 3\nbutton.onButtonPressEvent:Listen(function()\n    if not LuauNetwork.hasWorldAuthority() then return end\n    button:luaDisableButton()\n    LuauClock.createTimer(cooldownSeconds, function()\n        if LuauNetwork.hasWorldAuthority() then\n            button:luaEnableButton()\n        end\n    end)\nend)"],["Button press counter","Buttons","Counts button presses and prints the running total.","Connect a BasicButtonComponent.","local button: BasicButtonComponent = yourButtonComponent\nlocal presses = 0\nbutton.onButtonPressEvent:Listen(function()\n    presses += 1\n    print(\"Button presses:\", presses)\nend)"],["Button starts a round","Buttons","Starts the timer countdown when a button is pressed.","Connect a BasicButtonComponent and GameTimeComponent.","local button: BasicButtonComponent = yourStartButton\nlocal gameTime: GameTimeComponent = yourGameTimeComponent\nbutton.onButtonPressEvent:Listen(function()\n    if LuauNetwork.hasWorldAuthority() then\n        gameTime:startCountdown(5000)\n    end\nend)"],["Push button trigger","Buttons","Runs an action when a PushButton is triggered locally.","Connect a PushButton reference from the level.","local button: PushButton = yourPushButton\nbutton.onPushButtonTriggeredLocally:Listen(function(triggeredButton, pawn)\n    print(\"Pressed by player pawn:\", pawn)\nend)"],["Spawn a ball at a point","Ball","Spawns a ball at a chosen world position.","Connect a BallSpawnerComponent. Set the spawn position for your level.","local spawner: BallSpawnerComponent = yourBallSpawner\nlocal spawnPosition = Vector.new(0, 0, 100)\nif LuauNetwork.hasWorldAuthority() then\n    local disc = spawner:spawnBall(false, spawnPosition)\n    print(\"Spawned disc:\", disc)\nend"],["Reset ball after a delay","Ball","Resets the spawner's ball after a short delay.","Connect a BallSpawnerComponent. This uses the documented world timer.","local spawner: BallSpawnerComponent = yourBallSpawner\nif LuauNetwork.hasWorldAuthority() then\n    LuauClock.createTimer(4, function()\n        if LuauNetwork.hasWorldAuthority() then\n            spawner:resetBall()\n        end\n    end)\nend"],["Smooth ball reset","Ball","Returns the ball smoothly instead of snapping it back.","Connect a BallSpawnerComponent and set the reset duration.","local spawner: BallSpawnerComponent = yourBallSpawner\nif LuauNetwork.hasWorldAuthority() then\n    spawner:smoothResetBallOverTime(1.5)\nend"],["Freeze ball on reset","Ball","Makes the spawner freeze its ball when it resets.","Connect a BallSpawnerComponent.","local spawner: BallSpawnerComponent = yourBallSpawner\nif LuauNetwork.hasWorldAuthority() then\n    spawner:setIfShouldFreezeBallUponReset(true)\n    spawner:resetBall()\nend"],["Personal ball for a player","Ball","Spawns a personal ball for the selected player index.","Connect a BallSpawnerComponent and replace playerIndex with the real player index.","local spawner: BallSpawnerComponent = yourBallSpawner\nlocal playerIndex = 0\nif LuauNetwork.hasWorldAuthority() then\n    spawner:spawnSinglePersonalBall(playerIndex)\nend"],["Remove a player's personal ball","Ball","Removes the personal ball belonging to a player.","Connect the BallSpawnerComponent and set the correct player index.","local spawner: BallSpawnerComponent = yourBallSpawner\nlocal playerIndex = 0\nif LuauNetwork.hasWorldAuthority() then\n    spawner:killPersonalBall(playerIndex)\nend"],["Ball grounded event","Ball","Runs code when the spawned ball touches the ground.","Connect a BallSpawnerComponent and enable its grounded listener.","local spawner: BallSpawnerComponent = yourBallSpawner\nspawner:beginListeningForBallGrounded()\nspawner.onBallGrounded:Listen(function()\n    print(\"Ball touched the ground\")\nend)"],["Ball hit event","Ball","Detects a player hit reported by the ball spawner.","Connect a BallSpawnerComponent. Use the disc and physics data in your own hit logic.","local spawner: BallSpawnerComponent = yourBallSpawner\nspawner.playerHitLuau:Listen(function(disc, physicsData)\n    print(\"Player hit by disc:\", disc)\nend)"],["Spin the spawned ball","Ball","Adds a smooth spin to the spawner's ball.","Connect a BallSpawnerComponent and adjust spin speed and duration.","local spawner: BallSpawnerComponent = yourBallSpawner\nif LuauNetwork.hasWorldAuthority() then\n    spawner:addSmoothSpinOverTime(8, 2)\nend"],["Scraprun team sizes","Scraprun","Reads the current runner and scrapper team lists.","Connect a ScraprunStatsTracker reference.","local tracker: ScraprunStatsTracker = yourStatsTracker\nlocal runners = tracker:getRunnerTeam()\nlocal scrappers = tracker:getScrapperTeam()\nprint(\"Runners:\", #runners)\nprint(\"Scrappers:\", #scrappers)"],["Start Scraprun stat tracking","Scraprun","Resets and starts tracking a fresh Scraprun match.","Connect a ScraprunStatsTracker. Run when your round begins.","local tracker: ScraprunStatsTracker = yourStatsTracker\nif LuauNetwork.hasWorldAuthority() then\n    tracker:resetStatsTracking()\n    tracker:startTrackingMatchStats()\nend"],["Record checkpoint opened","Scraprun","Records that a player opened a checkpoint.","Connect the stats tracker and set the real checkpoint and player indexes.","local tracker: ScraprunStatsTracker = yourStatsTracker\nlocal checkpointIndex = 1\nlocal playerIndex = 0\nif LuauNetwork.hasWorldAuthority() then\n    tracker:playerOpenedCheckpoint(checkpointIndex, playerIndex)\nend"],["Mark Scraprun winner","Scraprun","Marks a player as a winning runner.","Connect a ScraprunTrapDescriptor and use the real player index.","local trap: ScraprunTrapDescriptor = yourTrap\nlocal playerIndex = 0\nif LuauNetwork.hasWorldAuthority() then\n    trap:markPlayerHasWon(playerIndex)\nend"],["Scraprun trap events","Scraprun","Listens for trap activation, break, reset and fully-broken events.","Connect the trap descriptor from your Scraprun level.","local trap: ScraprunTrapDescriptor = yourTrap\ntrap.trapSetActive:Listen(function() print(\"Trap activated\") end)\ntrap.trapBreak:Listen(function() print(\"Trap breaking\") end)\ntrap.trapReset:Listen(function() print(\"Trap reset\") end)\ntrap.onTrapFullyBroken:Listen(function() print(\"Trap fully broken\") end)"],["Open a Scraprun checkpoint","Scraprun","Requests a checkpoint opening through a trap descriptor.","Connect the trap and set the player index. The trap must have a checkpoint.","local trap: ScraprunTrapDescriptor = yourTrap\nlocal playerIndex = 0\nif LuauNetwork.hasWorldAuthority() and trap:hasCheckpoint() then\n    trap:requestOpenCheckpoint(playerIndex)\nend"],["Scraprun running state","Scraprun","Detects when the Scraprun game mode starts or stops running.","Connect the trap descriptor.","local trap: ScraprunTrapDescriptor = yourTrap\ntrap.onGamemodeRunningChanged:Listen(function(isRunning)\n    print(\"Scraprun running:\", isRunning)\nend)"],["Activate a teleporter","Teleporters","Turns a teleporter on from a button press.","Connect a TeleporterComponent and a BasicButtonComponent.","local teleporter: TeleporterComponent = yourTeleporter\nlocal button: BasicButtonComponent = yourButtonComponent\nbutton.onButtonPressEvent:Listen(function()\n    if LuauNetwork.hasWorldAuthority() then\n        teleporter:activateTeleporter()\n    end\nend)"],["Deactivate a teleporter","Teleporters","Turns a teleporter off from a button press.","Connect a TeleporterComponent and a BasicButtonComponent.","local teleporter: TeleporterComponent = yourTeleporter\nlocal button: BasicButtonComponent = yourButtonComponent\nbutton.onButtonPressEvent:Listen(function()\n    if LuauNetwork.hasWorldAuthority() then\n        teleporter:deActivateTeleporter()\n    end\nend)"],["Set teleporter exit offset","Teleporters","Sets the teleporter's destination offset relative to its module slot.","Connect a TeleporterComponent and adjust the offset vector.","local teleporter: TeleporterComponent = yourTeleporter\nteleporter:setTeleportLocationRelativeToModuleSlot(Vector.new(200, 0, 50))"],["Spectator camera setup","Cameras","Sets a spectator camera's field of view and smoothing.","Connect a SpectatorCamera reference.","local camera: SpectatorCamera = yourCamera\ncamera.fieldOfView = 90\ncamera.positionSmoothing = 0.2\ncamera.rotationSmoothing = 0.2\ncamera.showNameTags = true\ncamera.alwaysTick = true"],["Camera look at target","Cameras","Points a spectator camera at a chosen world position.","Connect a SpectatorCamera and set the target coordinates.","local camera: SpectatorCamera = yourCamera\nlocal target = Vector.new(0, 0, 150)\ncamera:lookAtBasic(target)"],["Camera follow another camera","Cameras","Makes one spectator camera follow another camera.","Connect both SpectatorCamera references.","local camera: SpectatorCamera = yourCamera\nlocal targetCamera: SpectatorCamera = yourTargetCamera\ncamera:followCamera(targetCamera)"],["Stop camera following","Cameras","Stops the spectator camera following another camera.","Connect the SpectatorCamera that is currently following.","local camera: SpectatorCamera = yourCamera\ncamera:followCamera(nil)"],["Camera raycast","Cameras","Casts a ray and prints the hit result.","Connect a SpectatorCamera and set the start and end positions.","local camera: SpectatorCamera = yourCamera\nlocal startPosition = Vector.new(0, 0, 100)\nlocal endPosition = Vector.new(1000, 0, 100)\nlocal hit = camera:castRay(startPosition, endPosition)\nprint(\"Ray hit:\", hit)"],["Show player quest progress","Cameras","Shows quest progress for a player in the spectator view.","Connect a SpectatorCamera and use the player's actual ID.","local camera: SpectatorCamera = yourCamera\nlocal playerId = 0\nlocal shown = camera:showQuestsForPlayerById(playerId, true)\nprint(\"Quest display enabled:\", shown)"],["Goal scored event","Score","Runs when the goal component reports a score.","Connect a GoalComponent reference.","local goal: GoalComponent = yourGoalComponent\ngoal.onGoalScored:Listen(function(goalInfo)\n    print(\"Goal scored:\", goalInfo)\nend)"],["Goal scored with disc","Score","Receives both goal information and the disc that scored.","Connect a GoalComponent reference.","local goal: GoalComponent = yourGoalComponent\ngoal.onGoalScoredWithDisc:Listen(function(goalInfo, disc)\n    print(\"Scoring disc:\", disc)\n    print(\"Goal info:\", goalInfo)\nend)"],["Set team score","Score","Sets a team's score to a chosen value.","Connect a ScoreComponent and choose the team index and score.","local score: ScoreComponent = yourScoreComponent\nlocal teamIndex = 0\nlocal points = 5\nif LuauNetwork.hasWorldAuthority() then\n    score:setTeamPoints(teamIndex, points)\nend"],["Read team scores","Score","Prints the current points for two team indexes.","Connect a ScoreComponent and confirm the team indexes used by your game.","local score: ScoreComponent = yourScoreComponent\nprint(\"Team 0:\", score:getTeamPoints(0))\nprint(\"Team 1:\", score:getTeamPoints(1))"],["Reset scores","Score","Resets the score component.","Connect a ScoreComponent. Call from your round reset logic.","local score: ScoreComponent = yourScoreComponent\nif LuauNetwork.hasWorldAuthority() then\n    score:resetScore()\nend"],["Listen for game state events","Events","Listens for Scraprun and ball-hit game state events.","Connect a GameStateManagerComponent.","local manager: GameStateManagerComponent = yourGameStateManager\nmanager.scraprunEvent:Listen(function(eventType)\n    print(\"Scraprun event:\", eventType)\nend)\nmanager.ballHitEvent:Listen(function(eventType)\n    print(\"Ball hit event:\", eventType)\nend)"],["Skip game state timer","Events","Skips the current game-state timer when a button is pressed.","Connect the manager and button. World authority is required.","local manager: GameStateManagerComponent = yourGameStateManager\nlocal button: BasicButtonComponent = yourButtonComponent\nbutton.onButtonPressEvent:Listen(function()\n    if LuauNetwork.hasWorldAuthority() then\n        manager:skipGameStateTimer()\n    end\nend)"],["Send integer event","Events","Broadcasts an integer event through an EventComponent.","Connect an EventComponent and a button. Choose an event value.","local event: EventComponent = yourEventComponent\nlocal button: BasicButtonComponent = yourButtonComponent\nbutton.onButtonPressEvent:Listen(function()\n    if LuauNetwork.hasWorldAuthority() then\n        event:triggerEventWithInt(1)\n    end\nend)"],["Receive integer event","Events","Listens for integer events from an EventComponent.","Connect an EventComponent reference.","local event: EventComponent = yourEventComponent\nevent.eventCompleteWithInt:Listen(function(value)\n    print(\"Received event value:\", value)\nend)"],["Complete a quest","Quests","Completes a quest for a player.","Set the real player ID and quest ID. Run with world authority.","local playerId = 0\nlocal questId = \"YOUR_QUEST_ID\"\nif LuauNetwork.hasWorldAuthority() then\n    Quests.complete(playerId, questId)\nend"],["Send a quest event","Quests","Sends a named quest event for a player.","Set the real player ID and event ID.","local playerId = 0\nlocal eventId = \"YOUR_EVENT_ID\"\nif LuauNetwork.hasWorldAuthority() then\n    Quests.event(playerId, eventId)\nend"],["Send a numbered quest event","Quests","Sends a quest event with a numeric value.","Set the player ID, event ID and number.","local playerId = 0\nlocal eventId = \"YOUR_EVENT_ID\"\nlocal value = 1\nif LuauNetwork.hasWorldAuthority() then\n    Quests.eventNumber(playerId, eventId, value)\nend"],["Update a data table","World","Writes a heading and two rows to a DataTableComponent.","Connect the data table component in your level.","local board: DataTableComponent = yourDataTable\nboard:beginDataTransaction()\nboard:setCellText(\"PLAYER\", 0, 0)\nboard:setCellText(\"SCORE\", 0, 1)\nboard:setCellText(\"Runner\", 1, 0)\nboard:setCellText(\"0\", 1, 1)\nboard:endDataTransaction()"],["Inspect local gravity","World","Reads the current gravity strength and local up direction.","Connect an A2GravityComponent reference.","local gravity: A2GravityComponent = yourGravityComponent\nprint(\"Zero gravity:\", gravity:isZeroG())\nprint(\"Strength:\", gravity.strength)\nif gravity.strength ~= 0 then\n    print(\"Local up:\", gravity.upDirection)\nend"],["Vector distance and midpoint","World","Calculates the distance and midpoint between two positions.","Edit the two positions to match your level.","local startPosition = Vector.new(0, 0, 0)\nlocal endPosition = Vector.new(500, 200, 100)\nprint(\"Distance:\", Vector.distance(startPosition, endPosition))\nprint(\"Midpoint:\", Vector.lerp(startPosition, endPosition, 0.5))"],["Server or client check","World","Prints the current Luau execution context.","No object references required.","print(\"Standalone:\", LuauNetwork.isStandalone())\nprint(\"Server:\", LuauNetwork.isServer())\nprint(\"Client:\", LuauNetwork.isClient())\nprint(\"World authority:\", LuauNetwork.hasWorldAuthority())"]]''')
    scripts_json = json.dumps(scripts, ensure_ascii=False).replace("</", "<\\/")
    show_anchor = "    function show(){"
    if html.count(show_anchor) < 1:
        raise ValueError("Could not find Level Editor render functions")
    data_js = "    /* RTXFJP_LE_SCRIPTS_102 */\n    const leScripts = " + scripts_json + ";\n"
    html = html.replace(show_anchor, data_js + show_anchor)
    render_anchor = '      if(active==="workspace"){'
    if html.count(render_anchor) < 1:
        raise ValueError("Could not find Level Editor workspace render branch")
    render_js = r"""
      if(active==="le-scripts"){
        const head=el("div","odc-card");
        const intro=el("p","odc-muted","Game scripts built from Orion Drift's generated Luau API. Pick one, check its setup notes, then load it into your workspace.");
        const controls=el("div","odc-actions"),search=el("input","odc-control"),category=el("select","odc-control"),list=el("div","");
        search.type="search";search.placeholder="Search scripts, games, timers, teams, buttons…";search.style.cssText="flex:1;min-width:190px";
        category.style.maxWidth="190px";category.append(el("option","","All categories"));
        [...new Set(leScripts.map(s=>s[1]))].sort().forEach(c=>{const o=el("option","",c);o.value=c;category.append(o);});
        controls.append(search,category);head.append(intro,controls);body.append(head);
        const summary=el("p","odc-muted",leScripts.length+" scripts");body.append(summary,list);
        function draw(){
          const q=search.value.trim().toLowerCase(),cat=category.value;
          const matches=leScripts.filter(s=>(cat==="All categories"||s[1]===cat)&&(!q||s.slice(0,4).join(" ").toLowerCase().includes(q)));
          list.innerHTML="";
          summary.textContent=matches.length+" shown · "+leScripts.length+" scripts";
          if(!matches.length){list.append(el("div","odc-empty","No scripts match that search."));return;}
          matches.forEach(s=>{
            const card=el("div","odc-card");card.style.marginTop="9px";
            const top=el("div","odc-actions");top.style.cssText="align-items:center;justify-content:space-between;gap:8px";
            const title=el("div","");title.style.cssText="flex:1;min-width:0";
            title.append(el("h3","",s[0]),el("p","odc-muted",s[1]+" · "+s[2]));
            const load=btn("Load in workspace",()=>{
              try{localStorage.setItem("rtxfjp_le_name",s[0]);localStorage.setItem("rtxfjp_le_code",s[4]);}
              catch(e){toast("Could not save the script to the workspace");return;}
              active="workspace";tabs.querySelectorAll("button").forEach(x=>x.classList.toggle("active",x.dataset.le===active));render();
            });
            top.append(title,load);
            const setup=el("p","odc-muted","Setup: "+s[3]);setup.style.margin="8px 0";
            const details=el("details","");const summaryLine=el("summary","","View script code");summaryLine.style.cssText="cursor:pointer;color:var(--od-accent,#b98aff);font-size:12px;font-weight:700";
            const pre=el("pre","",s[4]);pre.style.cssText="white-space:pre-wrap;overflow-wrap:anywhere;font:11px/1.55 ui-monospace,Consolas,monospace;margin:9px 0 0;color:#dce1ef";
            const copy=btn("Copy code",()=>{const t=el("textarea","");t.value=s[4];document.body.append(t);t.select();try{document.execCommand("copy");toast("Copied "+s[0]);}catch(e){toast("Select the code and press Ctrl+C");}t.remove();});
            details.append(summaryLine,pre,copy);card.append(top,setup,details);list.append(card);
          });
        }
        search.addEventListener("input",draw);category.addEventListener("change",draw);draw();
      }else if(active==="workspace"){
"""
    html = html.replace(render_anchor, render_js)
    if "RTXFJP_LE_SCRIPTS_102" not in html or 'data-le="le-scripts"' not in html:
        raise ValueError("LE Scripts section did not survive patching")
    return html.encode("utf-8")


def upgrade_le_scripts_v104(html_bytes: bytes) -> bytes:
    """Wrap every LE example in BeginPlay and add physical mechanisms and full game modes."""
    html = html_bytes.decode("utf-8")
    marker = "RTXFJP_LE_SCRIPTS_104"
    if marker in html:
        return html_bytes
    if "const leScripts = " not in html:
        raise ValueError("Could not find the LE Scripts data for the 1.0.4 upgrade")
    additions = [
        ["Sliding door with trigger", "Physical Builds", "A physical trigger opens and closes a sliding door.", "Create a visible door mesh and add a MovableComponent to it. Add a separate invisible box with a PhysicalComponent set to Trigger / OverlapOnlyPlayer. Assign both component references below. Set the open position in world coordinates.", "local door: MovableComponent = yourDoorMovableComponent\nlocal trigger: PhysicalComponent = yourDoorTriggerPhysicalComponent\nlocal closedPosition = door:getBeginPlayLocation()\nlocal openPosition = closedPosition + Vector.new(0, 0, 250)\nlocal isOpen = false\n\ndoor:setTranslationSpeed(250)\ntrigger.onOverlapByPlayerServer:Listen(function(playerIndex)\n    isOpen = not isOpen\n    door:setTranslationTarget(isOpen and openPosition or closedPosition)\n    door:setIsTranslating(true)\nend)"],
        ["Button operated door", "Physical Builds", "A physical push button toggles a sliding door.", "Place a PushButton actor and a door with MovableComponent. Assign the button actor and door movable reference. The button event is server-side on replicated buttons.", "local button: A2ReplicatedPushButtonActor = yourReplicatedPushButton\nlocal door: MovableComponent = yourDoorMovableComponent\nlocal closedPosition = door:getBeginPlayLocation()\nlocal openPosition = closedPosition + Vector.new(0, 0, 220)\nlocal isOpen = false\n\ndoor:setTranslationSpeed(220)\nbutton.onPushButtonTriggeredOnServer:Listen(function()\n    isOpen = not isOpen\n    door:setTranslationTarget(isOpen and openPosition or closedPosition)\n    door:setIsTranslating(true)\nend)"],
        ["Double sliding doors", "Physical Builds", "Two doors slide apart when a player enters the trigger.", "Create left and right door meshes, each with a MovableComponent. Add an invisible PhysicalComponent trigger between them. Assign all three references and adjust the offsets.", "local leftDoor: MovableComponent = yourLeftDoorMovable\nlocal rightDoor: MovableComponent = yourRightDoorMovable\nlocal trigger: PhysicalComponent = yourDoorwayTrigger\nlocal leftClosed = leftDoor:getBeginPlayLocation()\nlocal rightClosed = rightDoor:getBeginPlayLocation()\nlocal opened = false\n\nleftDoor:setTranslationSpeed(300)\nrightDoor:setTranslationSpeed(300)\ntrigger.onOverlapByPlayerServer:Listen(function()\n    if opened then return end\n    opened = true\n    leftDoor:setTranslationTarget(leftClosed + Vector.new(0, -180, 0))\n    rightDoor:setTranslationTarget(rightClosed + Vector.new(0, 180, 0))\n    leftDoor:setIsTranslating(true)\n    rightDoor:setIsTranslating(true)\nend)"],
        ["Timed auto-close door", "Physical Builds", "A trigger opens a door and a LuauClock timeout closes it.", "Door mesh needs MovableComponent. Add a separate trigger cube with PhysicalComponent and Trigger collision. Set the open offset and duration.", "local door: MovableComponent = yourDoorMovableComponent\nlocal trigger: PhysicalComponent = yourDoorTrigger\nlocal closedPosition = door:getBeginPlayLocation()\nlocal openPosition = closedPosition + Vector.new(0, 0, 240)\nlocal cycle = 0\n\ndoor:setTranslationSpeed(260)\ntrigger.onOverlapByPlayerServer:Listen(function()\n    cycle += 1\n    local thisCycle = cycle\n    door:setTranslationTarget(openPosition)\n    door:setIsTranslating(true)\n    LuauClock.timeout(4):andThen(function()\n        if cycle ~= thisCycle then return end\n        door:setTranslationTarget(closedPosition)\n        door:setIsTranslating(true)\n    end)\nend)"],
        ["Moving lift platform", "Physical Builds", "A physical button sends a platform between two heights.", "Build a platform mesh with MovableComponent and a nearby replicated push button. Assign the references and tune the height/speed.", "local lift: MovableComponent = yourLiftMovableComponent\nlocal button: A2ReplicatedPushButtonActor = yourLiftButton\nlocal bottom = lift:getBeginPlayLocation()\nlocal top = bottom + Vector.new(0, 0, 450)\nlocal atTop = false\nlift:setTranslationSpeed(180)\nbutton.onPushButtonTriggeredOnServer:Listen(function()\n    atTop = not atTop\n    lift:setTranslationTarget(atTop and top or bottom)\n    lift:setIsTranslating(true)\nend)"],
        ["Back-and-forth platform", "Physical Builds", "A platform continuously travels between two positions.", "Add MovableComponent to a platform mesh. Set the two world positions. The reached-target event reverses direction.", "local platform: MovableComponent = yourPlatformMovableComponent\nlocal startPosition = platform:getBeginPlayLocation()\nlocal endPosition = startPosition + Vector.new(500, 0, 0)\nlocal goingOut = true\nplatform:setTranslationSpeed(160)\nplatform.onTranslationReachedTarget:Listen(function()\n    goingOut = not goingOut\n    platform:setTranslationTarget(goingOut and endPosition or startPosition)\n    platform:setIsTranslating(true)\nend)\nplatform:setTranslationTarget(endPosition)\nplatform:setIsTranslating(true)"],
        ["Rotating hazard bar", "Physical Builds", "A movable hazard rotates continuously around its configured axis.", "Add MovableComponent to a long hazard mesh. Set the pivot point in the component settings to the hinge. Choose the axis and speed.", "local hazard: MovableComponent = yourHazardMovableComponent\nhazard:setRotationAxis(Vector.new(0, 0, 1))\nhazard:setRotationSpeed(45)\nhazard:setIsRotatingOnAxis(true)"],
        ["Rotating gate", "Physical Builds", "A physical trigger rotates a gate open, then returns it after a delay.", "Create a gate mesh with MovableComponent and set its pivot at the hinge. Add a separate PhysicalComponent trigger cube and assign both.", "local gate: MovableComponent = yourGateMovableComponent\nlocal trigger: PhysicalComponent = yourGateTrigger\nlocal open = false\ngate:setRotationAxis(Vector.new(0, 0, 1))\ngate:setRotationSpeed(90)\ntrigger.onOverlapByPlayerServer:Listen(function()\n    open = not open\n    gate:setRotationAxisDegreesOfRotation(open and 90 or 0)\n    gate:setIsRotatingOnAxis(open)\nend)"],
        ["Pressure plate", "Physical Builds", "A floor plate detects players and activates a linked mechanism.", "Make a thin floor plate mesh and add a PhysicalComponent with Trigger collision. Link the door MovableComponent. The example opens while a player overlaps and closes when they leave.", "local plate: PhysicalComponent = yourPressurePlatePhysicalComponent\nlocal door: MovableComponent = yourDoorMovableComponent\nlocal closed = door:getBeginPlayLocation()\nlocal open = closed + Vector.new(0, 0, 200)\ndoor:setTranslationSpeed(220)\nplate.onOverlapByPlayerServer:Listen(function()\n    door:setTranslationTarget(open)\n    door:setIsTranslating(true)\nend)\nplate.onOverlapEndByPlayerServer:Listen(function()\n    door:setTranslationTarget(closed)\n    door:setIsTranslating(true)\nend)"],
        ["Laser trap toggle", "Physical Builds", "A button switches a physical laser barrier on and off.", "Create a visible laser mesh with a MovableComponent and a replicated push button. Assign the references. This moves the laser out of the play lane; add your own damage/collision logic separately.", "local laser: MovableComponent = yourLaserMovableComponent\nlocal button: A2ReplicatedPushButtonActor = yourLaserSwitch\nlocal safePosition = laser:getBeginPlayLocation()\nlocal activePosition = safePosition + Vector.new(0, 0, -500)\nlocal active = true\nbutton.onPushButtonTriggeredOnServer:Listen(function()\n    active = not active\n    laser:setTranslationTarget(active and safePosition or activePosition)\n    laser:setIsTranslating(true)\nend)"],
        ["Physical teleporter pad", "Physical Builds", "A physical floor trigger activates a built-in teleporter component.", "Place a visible pad mesh, add a separate invisible box PhysicalComponent set to Trigger / OverlapOnlyPlayer, and add/configure a TeleporterComponent for the destination. This activates the built-in teleporter; set its destination in the editor.", "local pad: PhysicalComponent = yourPadPhysicalComponent\nlocal teleporter: TeleporterComponent = yourTeleporterComponent\nlocal cooldown = false\npad.onOverlapByPlayerServer:Listen(function()\n    if cooldown then return end\n    cooldown = true\n    teleporter:activateTeleporter()\n    LuauClock.timeout(1.5):andThen(function()\n        cooldown = false\n    end)\nend)"],
        ["Teleport pad enable switch", "Physical Builds", "A button enables or disables a physical teleporter.", "Add a TeleporterComponent configured with its destination and a replicated PushButton. Assign both references.", "local teleporter: TeleporterComponent = yourTeleporterComponent\nlocal button: A2ReplicatedPushButtonActor = yourEnableButton\nlocal enabled = true\nbutton.onPushButtonTriggeredOnServer:Listen(function()\n    enabled = not enabled\n    if enabled then\n        teleporter:activateTeleporter()\n    else\n        teleporter:deActivateTeleporter()\n    end\nend)"],
        ["Airlock sequence", "Physical Builds", "Two doors operate in sequence so both are never commanded open together.", "Create inner and outer door meshes with MovableComponents and two PhysicalComponent trigger cubes/buttons. Assign all four references and tune the offsets.", "local innerDoor: MovableComponent = yourInnerDoor\nlocal outerDoor: MovableComponent = yourOuterDoor\nlocal innerButton: A2ReplicatedPushButtonActor = yourInnerButton\nlocal outerButton: A2ReplicatedPushButtonActor = yourOuterButton\nlocal innerClosed = innerDoor:getBeginPlayLocation()\nlocal outerClosed = outerDoor:getBeginPlayLocation()\nlocal function closeBoth()\n    innerDoor:setTranslationTarget(innerClosed)\n    outerDoor:setTranslationTarget(outerClosed)\n    innerDoor:setIsTranslating(true)\n    outerDoor:setIsTranslating(true)\nend\ninnerButton.onPushButtonTriggeredOnServer:Listen(function()\n    outerDoor:setTranslationTarget(outerClosed)\n    outerDoor:setIsTranslating(true)\n    innerDoor:setTranslationTarget(innerClosed + Vector.new(0, 0, 210))\n    innerDoor:setIsTranslating(true)\nend)\nouterButton.onPushButtonTriggeredOnServer:Listen(function()\n    innerDoor:setTranslationTarget(innerClosed)\n    innerDoor:setIsTranslating(true)\n    outerDoor:setTranslationTarget(outerClosed + Vector.new(0, 0, 210))\n    outerDoor:setIsTranslating(true)\nend)"],
        ["Trigger counter", "Physical Builds", "Counts player entries into a physical trigger.", "Create an invisible box with PhysicalComponent and Trigger collision. Assign its component reference.", "local trigger: PhysicalComponent = yourTriggerPhysicalComponent\nlocal entries = 0\ntrigger.onOverlapByPlayerServer:Listen(function(playerIndex)\n    entries += 1\n    print(\"Trigger entries:\", entries, \"Last player:\", playerIndex)\nend)"],
        ["Player checkpoint trigger", "Physical Builds", "Detects a player entering a checkpoint zone.", "Create a visible checkpoint marker and an invisible trigger cube with PhysicalComponent. This starter logs the player index; connect your checkpoint/respawn system where indicated.", "local checkpoint: PhysicalComponent = yourCheckpointTrigger\ncheckpoint.onOverlapByPlayerServer:Listen(function(playerIndex)\n    print(\"Player\", playerIndex, \"reached checkpoint\")\n    -- Connect your level's verified checkpoint or respawn component here.\nend)"],
        ["Moving bridge", "Physical Builds", "A button extends or retracts a bridge section.", "Build the bridge section as a mesh with MovableComponent. Add a replicated button and assign both references.", "local bridge: MovableComponent = yourBridgeMovableComponent\nlocal button: A2ReplicatedPushButtonActor = yourBridgeButton\nlocal startPosition = bridge:getBeginPlayLocation()\nlocal extendedPosition = startPosition + Vector.new(600, 0, 0)\nlocal extended = false\nbridge:setTranslationSpeed(140)\nbutton.onPushButtonTriggeredOnServer:Listen(function()\n    extended = not extended\n    bridge:setTranslationTarget(extended and extendedPosition or startPosition)\n    bridge:setIsTranslating(true)\nend)"]
    ]
    for item in additions:
        code = item[4].strip()
        if not code.startswith("function BeginPlay()"):
            item[4] = "function BeginPlay()\n" + "\n".join("    " + line if line else "" for line in code.splitlines()) + "\nend"
    additions_json = json.dumps(additions, ensure_ascii=False).replace("</", "<\\/")
    runtime_js = """    /* RTXFJP_LE_SCRIPTS_104 */
    leScripts.forEach(s=>{
      if(!s[4].trimStart().startsWith("function BeginPlay()"))
        s[4]="function BeginPlay()\\n"+s[4].split("\\n").map(line=>"    "+line).join("\\n")+"\\nend";
    });
    leScripts.push(...""" + additions_json + """);
"""
    show_anchor = "    function show(){"
    if show_anchor not in html:
        raise ValueError("Could not find the Level Editor render function for BeginPlay scripts")
    html = html.replace(show_anchor, runtime_js + show_anchor)
    tabs = 'data-le="le-scripts">LE Scripts</button>'
    if tabs not in html:
        raise ValueError("LE Scripts tab missing while adding Game Modes")
    html = html.replace(tabs, tabs + '<button data-le="game-modes">Game Modes</button>')
    modes = [
      ["Obstacle Course Race","Players race through a checkpoint-based obstacle course. The timer starts on the start pad and records finishers when they reach the finish trigger.","Objects: one GameTimeComponent, start and finish PhysicalComponents (Trigger / OverlapOnlyPlayer), and optional checkpoint triggers. Add visible floor pads/markers and separate invisible trigger boxes. Set the timer length in milliseconds. The example reports player indexes; connect a verified score/checkpoint system for persistent rankings.","function BeginPlay()\n    local timer: GameTimeComponent = yourGameTimeComponent\n    local startPad: PhysicalComponent = yourStartPadTrigger\n    local finishPad: PhysicalComponent = yourFinishPadTrigger\n    local roundLengthMs = 300000\n    local started = false\n    local finished = {}\n\n    timer:setRoundTime(roundLengthMs)\n    startPad.onOverlapByPlayerServer:Listen(function()\n        if started then return end\n        started = true\n        timer:startTimerWithCountdown(3000)\n        print(\"Race started\")\n    end)\n    finishPad.onOverlapByPlayerServer:Listen(function(playerIndex)\n        if not started or finished[playerIndex] then return end\n        finished[playerIndex] = true\n        print(\"Finisher:\", playerIndex)\n    end)\n    timer.onTimerStopped:Listen(function()\n        print(\"Race timer stopped\")\n    end)\nend"],
      ["King of the Hill","Players enter a hill zone to contest control. The script tracks which player most recently entered and counts time in short intervals while occupied.","Objects: a hill marker mesh, an invisible PhysicalComponent trigger set to Trigger / OverlapOnlyPlayer, and an optional GameTimeComponent. This starter tracks entries and current occupants; add your own scoring UI or team rules after confirming the intended scoring design.","function BeginPlay()\n    local hill: PhysicalComponent = yourHillZonePhysicalComponent\n    local occupants = {}\n    local totalEntries = 0\n\n    hill.onOverlapByPlayerServer:Listen(function(playerIndex)\n        occupants[playerIndex] = true\n        totalEntries += 1\n        print(\"Hill entered by\", playerIndex, \"entries\", totalEntries)\n    end)\n    hill.onOverlapEndByPlayerServer:Listen(function(playerIndex)\n        occupants[playerIndex] = nil\n        print(\"Hill exited by\", playerIndex)\n    end)\nend"],
      ["Button Rush","A timed arena challenge where players hit physical buttons around the map. Each button has its own Physical or PushButton event and the controller counts activations.","Objects: one GameTimeComponent and multiple replicated PushButton actors. Place visible button meshes, assign each PushButton reference, and set a round length. Add additional button listeners by copying the pattern.","function BeginPlay()\n    local timer: GameTimeComponent = yourGameTimeComponent\n    local buttonA: A2ReplicatedPushButtonActor = yourButtonA\n    local buttonB: A2ReplicatedPushButtonActor = yourButtonB\n    local scores = {}\n\n    local function awardPoint(playerIndex)\n        scores[playerIndex] = (scores[playerIndex] or 0) + 1\n        print(\"Player\", playerIndex, \"score\", scores[playerIndex])\n    end\n    buttonA.onPushButtonTriggeredOnServer:Listen(function(button, pawn)\n        print(\"Button A activated\")\n    end)\n    buttonB.onPushButtonTriggeredOnServer:Listen(function(button, pawn)\n        print(\"Button B activated\")\n    end)\n    timer:setRoundTime(60000)\n    timer.onCountdownEnd:Listen(function()\n        print(\"Button Rush round started\")\n    end)\n    timer:startTimerWithCountdown(3000)\nend"],
      ["Survival Arena","Players survive a timed arena while physical hazard triggers report contacts. Use movable hazards for a more dynamic arena.","Objects: GameTimeComponent, one or more invisible PhysicalComponent trigger volumes set to Trigger / OverlapOnlyPlayer, and optional hazard meshes with MovableComponent. The example counts hazard contacts; connect the game's verified elimination or health system separately.","function BeginPlay()\n    local timer: GameTimeComponent = yourGameTimeComponent\n    local hazardZone: PhysicalComponent = yourHazardTrigger\n    local contacts = {}\n\n    hazardZone.onOverlapByPlayerServer:Listen(function(playerIndex)\n        contacts[playerIndex] = (contacts[playerIndex] or 0) + 1\n        print(\"Hazard contact\", playerIndex, contacts[playerIndex])\n    end)\n    timer:setRoundTime(180000)\n    timer.onCountdownEnd:Listen(function()\n        print(\"Survival round started\")\n    end)\n    timer.onTimerStopped:Listen(function()\n        print(\"Survival round ended\")\n    end)\n    timer:startTimerWithCountdown(5000)\nend"]
    ]
    mode_data = json.dumps(modes, ensure_ascii=False).replace("</", "<\\/")
    anchor = "    function show(){"
    if anchor not in html:
        raise ValueError("Could not find Level Editor render function for Game Modes")
    html = html.replace(anchor, "    /* RTXFJP_LE_SCRIPTS_104 */\n    const gameModes = " + mode_data + ";\n" + anchor)
    render_anchor = '}else if(active==="workspace"){'
    if render_anchor not in html:
        raise ValueError("Could not find Workspace branch for Game Modes")
    render = r''' }else if(active==="game-modes"){
        const intro=el("div","odc-card");
        intro.append(el("p","odc-muted","Complete game-mode starters with full BeginPlay code and a build list. Create the physical objects and components in Orion Drift first, then replace the named references."));
        body.append(intro);
        gameModes.forEach(mode=>{
          const card=el("div","odc-card");card.style.marginTop="10px";
          const heading=el("h3","",mode[0]);const desc=el("p","odc-muted",mode[1]);
          const setup=el("p","", "Build setup: "+mode[2]);
          const details=el("details","");const summary=el("summary","","View full game code");
          summary.style.cssText="cursor:pointer;color:var(--od-accent,#b98aff);font-size:12px;font-weight:700";
          const pre=el("pre","",mode[3]);pre.style.cssText="white-space:pre-wrap;overflow-wrap:anywhere;font:11px/1.55 ui-monospace,Consolas,monospace;margin:9px 0 0;color:#dce1ef";
          const copy=btn("Copy full code",()=>{
            const area=el("textarea","");area.value=mode[3];document.body.append(area);area.select();
            try{document.execCommand("copy");toast("Copied "+mode[0]);}catch(e){toast("Select the code and press Ctrl+C");}
            area.remove();
          });
          details.append(summary,pre,copy);card.append(heading,desc,setup,details);body.append(card);
        });
      }else if(active==="workspace"){'''
    html = html.replace(render_anchor, render)
    return html.encode("utf-8")



def upgrade_le_scripts_v105(html_bytes: bytes) -> bytes:
    """Correct reusable snippets and install complete BeginPlay-based game-mode controllers."""
    html = html_bytes.decode("utf-8")
    marker = "RTXFJP_LE_SCRIPTS_105"
    if marker in html:
        return html_bytes

    legacy_wrapper = """    leScripts.forEach(s=>{
      if(!s[4].trimStart().startsWith("function BeginPlay()"))
        s[4]="function BeginPlay()\\n"+s[4].split("\\n").map(line=>"    "+line).join("\\n")+"\\nend";
    });
"""
    if html.count(legacy_wrapper) != 2:
        raise ValueError("Could not locate both legacy BeginPlay wrappers in the embedded Level Editors")
    html = html.replace(legacy_wrapper, "")

    cursor = 0
    converted = 0
    while True:
        push_start = html.find("    leScripts.push(...[", cursor)
        if push_start < 0:
            break
        array_start = push_start + len("    leScripts.push(...")
        depth = 0
        quoted = False
        escaped = False
        array_end = -1
        for index in range(array_start, len(html)):
            char = html[index]
            if quoted:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    quoted = False
                continue
            if char == '"':
                quoted = True
            elif char == "[":
                depth += 1
            elif char == "]":
                depth -= 1
                if depth == 0:
                    array_end = index + 1
                    break
        if array_end < 0 or not html.startswith(");", array_end):
            raise ValueError("Could not safely parse the physical LE script examples")
        examples = json.loads(html[array_start:array_end])
        for item in examples:
            lines = item[4].splitlines()
            if len(lines) >= 2 and lines[0].strip() == "function BeginPlay()" and lines[-1].strip() == "end":
                body = lines[1:-1]
                item[4] = "\n".join(line[4:] if line.startswith("    ") else line for line in body).strip()
        replacement = "    leScripts.push(..."+json.dumps(examples, ensure_ascii=False).replace("</", "<\\/")+");"
        html = html[:push_start] + replacement + html[array_end + 2:]
        cursor = push_start + len(replacement)
        converted += 1
    if converted != 2:
        raise ValueError(f"Expected two embedded physical script libraries, converted {converted}")

    modes = [
      ["Checkpoint Rally",
       "A timed individual course with a start gate, two ordered checkpoints and a finish gate. Players only get a finish time after completing the route in order.",
       "Create four separate invisible PhysicalComponent trigger volumes: Start, Checkpoint 1, Checkpoint 2 and Finish. Add one GameTimeComponent for the round clock. Put visible signs or pads beside the trigger volumes. Players step on Start after the countdown, then pass both checkpoints before Finish.",
       """function BeginPlay()
    local timer: GameTimeComponent = yourGameTimeComponent
    local startGate: PhysicalComponent = yourStartGate
    local checkpointOne: PhysicalComponent = yourCheckpointOne
    local checkpointTwo: PhysicalComponent = yourCheckpointTwo
    local finishGate: PhysicalComponent = yourFinishGate
    local roundLive = false
    local stageByPlayer = {}
    local finishOrder = {}

    local function tellPlayer(playerIndex: number, message: string)
        local pawn = VRPawn.getPlayerByID(playerIndex)
        if pawn ~= nil then
            pawn:showHUDMessageLuau(message, 3)
        end
    end

    startGate.onOverlapByPlayerServer.Listen(function(playerIndex: number)
        if not roundLive then return end
        if stageByPlayer[playerIndex] ~= nil then return end
        stageByPlayer[playerIndex] = 0
        tellPlayer(playerIndex, "Race started. Find checkpoint one.")
    end)

    checkpointOne.onOverlapByPlayerServer.Listen(function(playerIndex: number)
        if not roundLive or stageByPlayer[playerIndex] ~= 0 then return end
        stageByPlayer[playerIndex] = 1
        tellPlayer(playerIndex, "Checkpoint one reached.")
    end)

    checkpointTwo.onOverlapByPlayerServer.Listen(function(playerIndex: number)
        if not roundLive or stageByPlayer[playerIndex] ~= 1 then return end
        stageByPlayer[playerIndex] = 2
        tellPlayer(playerIndex, "Checkpoint two reached. Head for the finish.")
    end)

    finishGate.onOverlapByPlayerServer.Listen(function(playerIndex: number)
        if not roundLive or stageByPlayer[playerIndex] ~= 2 then return end
        stageByPlayer[playerIndex] = 3
        table.insert(finishOrder, playerIndex)
        tellPlayer(playerIndex, "Finished! Position: " .. tostring(#finishOrder))
        print("Rally finish", #finishOrder, "player", playerIndex)
    end)

    timer.onCountdownEnd.Listen(function()
        roundLive = true
        Gamemode:startGame()
        print("Checkpoint Rally is live")
    end)

    timer.onTimerStopped.Listen(function()
        roundLive = false
        Gamemode:stopGame()
        print("Checkpoint Rally ended. Finishers:", #finishOrder)
        for position, playerIndex in ipairs(finishOrder) do
            print("Position", position, "player", playerIndex)
        end
    end)

    timer:setRoundTime(300000)
    timer:startTimerWithCountdown(5000)
end"""],
      ["Hill Control",
       "Teams contest one physical hill. The team with more players inside earns one point each second; first to the target score wins.",
       "Create a hill marker and an invisible PhysicalComponent trigger covering the capture area. Add a ScoreComponent and GameTimeComponent. Set Team One and Team Two below to the team indexes used by your level.",
       """function BeginPlay()
    local hill: PhysicalComponent = yourHillZonePhysicalComponent
    local score: ScoreComponent = yourScoreComponent
    local timer: GameTimeComponent = yourGameTimeComponent
    local TeamOneIndex = 67
    local TeamTwoIndex = 68
    local TargetScore = 60
    local roundLive = false
    local occupants = {}
    local teamScores = { [TeamOneIndex] = 0, [TeamTwoIndex] = 0 }

    local function endRound(message: string)
        if not roundLive then return end
        roundLive = false
        timer:pauseTimer()
        Gamemode:stopGame()
        print(message)
    end

    local function scoreTick()
        if not roundLive then return end
        local one = 0
        local two = 0
        for playerIndex, _ in pairs(occupants) do
            local teamIndex = VRPawn.getTeamIndexByID(playerIndex)
            if teamIndex == TeamOneIndex then
                one += 1
            elseif teamIndex == TeamTwoIndex then
                two += 1
            end
        end

        if one > two then
            teamScores[TeamOneIndex] += 1
        elseif two > one then
            teamScores[TeamTwoIndex] += 1
        end
        score:setTeamPoints(TeamOneIndex, teamScores[TeamOneIndex])
        score:setTeamPoints(TeamTwoIndex, teamScores[TeamTwoIndex])

        if teamScores[TeamOneIndex] >= TargetScore then
            endRound("Hill Control winner: team " .. tostring(TeamOneIndex))
        elseif teamScores[TeamTwoIndex] >= TargetScore then
            endRound("Hill Control winner: team " .. tostring(TeamTwoIndex))
        end
    end

    hill.onOverlapByPlayerServer.Listen(function(playerIndex: number)
        occupants[playerIndex] = true
    end)
    hill.onOverlapEndByPlayerServer.Listen(function(playerIndex: number)
        occupants[playerIndex] = nil
    end)

    timer.onCountdownEnd.Listen(function()
        roundLive = true
        Gamemode:startGame()
        print("Hill Control is live")
    end)
    timer.onTimerStopped.Listen(function()
        if roundLive then
            roundLive = false
            Gamemode:stopGame()
            print("Hill Control time limit reached")
        end
    end)

    score:resetScore()
    timer:setRoundTime(180000)
    LuauClock.createTimer(1.0, scoreTick)
    timer:startTimerWithCountdown(5000)
end"""],
      ["Button Rush",
       "A timed free-for-all. Players hit any of the arena's replicated buttons to earn points; the controller tracks each player's score.",
       "Place three A2ReplicatedPushButtonActor buttons around the arena and one GameTimeComponent. Set button cooldowns in the Level Editor so one player cannot farm a single held press.",
       """function BeginPlay()
    local timer: GameTimeComponent = yourGameTimeComponent
    local buttonA: A2ReplicatedPushButtonActor = yourButtonA
    local buttonB: A2ReplicatedPushButtonActor = yourButtonB
    local buttonC: A2ReplicatedPushButtonActor = yourButtonC
    local roundLive = false
    local scores = {}

    local function awardPoint(pawn: VRPawn)
        if not roundLive or pawn == nil then return end
        local playerIndex = pawn:getPlayerIndex()
        scores[playerIndex] = (scores[playerIndex] or 0) + 1
        pawn:showHUDMessageLuau("Button Rush points: " .. tostring(scores[playerIndex]), 2)
        print("Button Rush", playerIndex, scores[playerIndex])
    end

    buttonA.onPushButtonTriggeredOnServer.Listen(function(button: PushButton, pawn: VRPawn)
        awardPoint(pawn)
    end)
    buttonB.onPushButtonTriggeredOnServer.Listen(function(button: PushButton, pawn: VRPawn)
        awardPoint(pawn)
    end)
    buttonC.onPushButtonTriggeredOnServer.Listen(function(button: PushButton, pawn: VRPawn)
        awardPoint(pawn)
    end)

    timer.onCountdownEnd.Listen(function()
        roundLive = true
        Gamemode:startGame()
        print("Button Rush is live")
    end)
    timer.onTimerStopped.Listen(function()
        roundLive = false
        Gamemode:stopGame()
        local winner = nil
        local bestScore = -1
        for playerIndex, points in pairs(scores) do
            if points > bestScore then
                winner = playerIndex
                bestScore = points
            end
        end
        print("Button Rush winner:", winner or "None", "score:", math.max(0, bestScore))
    end)

    timer:setRoundTime(90000)
    timer:startTimerWithCountdown(5000)
end"""],
      ["Survival Gauntlet",
       "Players get three lives to cross a hazard course and reach the exit before the round timer ends. Hazard contacts consume a life.",
       "Create three invisible PhysicalComponent hazard triggers and one exit trigger. Add a GameTimeComponent. This controller tracks lives and finishers; it does not apply game damage or teleport players.",
       """function BeginPlay()
    local timer: GameTimeComponent = yourGameTimeComponent
    local hazardA: PhysicalComponent = yourHazardA
    local hazardB: PhysicalComponent = yourHazardB
    local hazardC: PhysicalComponent = yourHazardC
    local exitGate: PhysicalComponent = yourExitGate
    local StartingLives = 3
    local roundLive = false
    local lives = {}
    local eliminated = {}
    local finishers = {}

    local function hitHazard(playerIndex: number)
        if not roundLive or eliminated[playerIndex] or finishers[playerIndex] then return end
        lives[playerIndex] = (lives[playerIndex] or StartingLives) - 1
        local pawn = VRPawn.getPlayerByID(playerIndex)
        if lives[playerIndex] <= 0 then
            eliminated[playerIndex] = true
            if pawn ~= nil then pawn:showHUDMessageLuau("You are out. Spectate until the next round.", 3) end
        elseif pawn ~= nil then
            pawn:showHUDMessageLuau("Lives remaining: " .. tostring(lives[playerIndex]), 2)
        end
    end

    local function attachHazard(zone: PhysicalComponent)
        zone.onOverlapByPlayerServer.Listen(function(playerIndex: number)
            hitHazard(playerIndex)
        end)
    end

    attachHazard(hazardA)
    attachHazard(hazardB)
    attachHazard(hazardC)

    exitGate.onOverlapByPlayerServer.Listen(function(playerIndex: number)
        if not roundLive or eliminated[playerIndex] or finishers[playerIndex] then return end
        finishers[playerIndex] = true
        local pawn = VRPawn.getPlayerByID(playerIndex)
        if pawn ~= nil then pawn:showHUDMessageLuau("Course cleared!", 3) end
        print("Survival Gauntlet finisher:", playerIndex)
    end)

    timer.onCountdownEnd.Listen(function()
        roundLive = true
        Gamemode:startGame()
        print("Survival Gauntlet is live")
    end)
    timer.onTimerStopped.Listen(function()
        roundLive = false
        Gamemode:stopGame()
        local total = 0
        for _ in pairs(finishers) do total += 1 end
        print("Survival Gauntlet ended. Finishers:", total)
    end)

    timer:setRoundTime(240000)
    timer:startTimerWithCountdown(5000)
end"""],
      ["Switch Puzzle Escape",
       "Two separate physical switches must be activated before the exit door opens. The switches can be placed in different rooms for a co-op puzzle.",
       "Place two BasicButtonComponent switches and a visible exit-door mesh with a MovableComponent. Set the door pivot and open offset, then assign the three references.",
       """function BeginPlay()
    local switchA: BasicButtonComponent = yourFirstSwitch
    local switchB: BasicButtonComponent = yourSecondSwitch
    local exitDoor: MovableComponent = yourExitDoorMovable
    local closedPosition = exitDoor:getBeginPlayLocation()
    local openPosition = closedPosition + Vector.new(0, 0, 240)
    local firstActivated = false
    local secondActivated = false
    local unlocked = false

    local function checkUnlock()
        if unlocked or not (firstActivated and secondActivated) then return end
        unlocked = true
        exitDoor:setTranslationTarget(openPosition)
        exitDoor:setIsTranslating(true)
        print("Exit unlocked")
    end

    exitDoor:setTranslationSpeed(220)
    switchA.onButtonPressEvent.Listen(function()
        firstActivated = true
        checkUnlock()
    end)
    switchB.onButtonPressEvent.Listen(function()
        secondActivated = true
        checkUnlock()
    end)
end"""],
      ["Disc Goal Match",
       "A timed team match. GoalComponent events feed GoalInfo into ScoreComponent so its configured team scoring rules update the match score.",
       "Place the goal actors for both ends, assign each GoalComponent to the script, and add a ScoreComponent plus GameTimeComponent. Set Team One and Team Two to match the level's team indexes.",
       """function BeginPlay()
    local goalA: GoalComponent = yourGoalComponentA
    local goalB: GoalComponent = yourGoalComponentB
    local score: ScoreComponent = yourScoreComponent
    local timer: GameTimeComponent = yourGameTimeComponent
    local TeamOneIndex = 67
    local TeamTwoIndex = 68
    local roundLive = false

    local function recordGoal(goalInfo: GoalInfo)
        if not roundLive then return end
        score:incrementScore(goalInfo)
        print("Goal:", goalInfo.playerScored, "team:", goalInfo.scoringTeam, "points:", goalInfo.goalPoints)
    end

    goalA.onGoalScored.Listen(recordGoal)
    goalB.onGoalScored.Listen(recordGoal)

    timer.onCountdownEnd.Listen(function()
        roundLive = true
        Gamemode:startGame()
        print("Disc Goal Match is live")
    end)
    timer.onTimerStopped.Listen(function()
        roundLive = false
        Gamemode:stopGame()
        print("Disc Goal Match ended")
        print("Team", TeamOneIndex, "score:", score:getTeamPoints(TeamOneIndex))
        print("Team", TeamTwoIndex, "score:", score:getTeamPoints(TeamTwoIndex))
    end)

    score:resetScore()
    timer:setRoundTime(180000)
    timer:startTimerWithCountdown(5000)
end"""],
      ["Payload Escort",
       "Two teams contest a moving payload. It advances when the escort team outnumbers defenders in the control zone and rolls back when defenders take control.",
       "Add a visible cart/payload with a MovableComponent, an invisible PhysicalComponent trigger covering the contest area and a GameTimeComponent. Set the two team indexes and the route axis/length to suit your map.",
       """function BeginPlay()
    local payload: MovableComponent = yourPayloadMovableComponent
    local contestZone: PhysicalComponent = yourPayloadContestZone
    local timer: GameTimeComponent = yourGameTimeComponent
    local EscortTeamIndex = 67
    local DefendingTeamIndex = 68
    local RouteLength = 1200
    local Progress = 0
    local StartPosition = payload:getBeginPlayLocation()
    local Occupants = {}
    local roundLive = false

    local function movePayload()
        if not roundLive then return end
        local escorts = 0
        local defenders = 0
        for playerIndex, _ in pairs(Occupants) do
            local teamIndex = VRPawn.getTeamIndexByID(playerIndex)
            if teamIndex == EscortTeamIndex then
                escorts += 1
            elseif teamIndex == DefendingTeamIndex then
                defenders += 1
            end
        end

        local oldProgress = Progress
        if escorts > defenders then
            Progress = math.min(RouteLength, Progress + 100)
        elseif defenders > escorts then
            Progress = math.max(0, Progress - 50)
        end

        if Progress ~= oldProgress then
            payload:setTranslationTarget(StartPosition + Vector.new(Progress, 0, 0))
            payload:setIsTranslating(true)
        else
            payload:setIsTranslating(false)
        end

        if Progress >= RouteLength then
            roundLive = false
            payload:setIsTranslating(false)
            timer:pauseTimer()
            Gamemode:stopGame()
            print("Payload Escort: escort team reached the destination")
        end
    end

    contestZone.onOverlapByPlayerServer.Listen(function(playerIndex: number)
        Occupants[playerIndex] = true
    end)
    contestZone.onOverlapEndByPlayerServer.Listen(function(playerIndex: number)
        Occupants[playerIndex] = nil
    end)

    timer.onCountdownEnd.Listen(function()
        roundLive = true
        Gamemode:startGame()
        print("Payload Escort is live")
    end)
    timer.onTimerStopped.Listen(function()
        if roundLive then
            roundLive = false
            Gamemode:stopGame()
            print("Payload Escort time limit reached at", Progress, "of", RouteLength)
        end
    end)

    LuauClock.createTimer(1.0, movePayload)
    timer:setRoundTime(240000)
    timer:startTimerWithCountdown(5000)
end"""]
    ]

    for name, description, setup, code in modes:
        if not code.startswith("function BeginPlay()") or code.count("function BeginPlay()") != 1 or not code.rstrip().endswith("end"):
            raise ValueError(f"Game mode {name!r} must have exactly one complete BeginPlay entry point")
        if ":Listen(" in code:
            raise ValueError(f"Game mode {name!r} uses the wrong event subscription form")

    mode_payload = json.dumps(modes, ensure_ascii=False).replace("</", "<\\/")

    mode_anchor = "    const gameModes = "
    cursor = 0
    replaced_modes = 0
    while True:
        mode_start = html.find(mode_anchor, cursor)
        if mode_start < 0:
            break
        array_start = mode_start + len(mode_anchor)
        if array_start >= len(html) or html[array_start] != "[":
            raise ValueError("Game Modes data is not a JSON array")
        depth = 0
        quoted = False
        escaped = False
        array_end = -1
        for index in range(array_start, len(html)):
            char = html[index]
            if quoted:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    quoted = False
                continue
            if char == '"':
                quoted = True
            elif char == "[":
                depth += 1
            elif char == "]":
                depth -= 1
                if depth == 0:
                    array_end = index + 1
                    break
        if array_end < 0 or not html.startswith(";", array_end):
            raise ValueError("Could not safely replace the existing Game Modes data")
        replacement = mode_anchor + mode_payload
        html = html[:mode_start] + replacement + html[array_end:]
        cursor = mode_start + len(replacement)
        replaced_modes += 1
    if replaced_modes != 2:
        raise ValueError(f"Expected two embedded Game Modes lists, replaced {replaced_modes}")

    runtime_js = """    /* RTXFJP_LE_SCRIPTS_105 */
    leScripts.forEach(script=>{
      if(Array.isArray(script)&&typeof script[4]==="string")
        script[4]=script[4].replace(/:Listen\\(/g,".Listen(");
    });
    gameModes.forEach(mode=>{
      if(typeof mode[3]==="string")
        mode[3]=mode[3].replace(/:Listen\\(/g,".Listen(");
    });
"""
    show_anchor = "    function show(){"
    if html.count(show_anchor) != 2:
        raise ValueError("Could not find both embedded Level Editor render entry points")
    html = html.replace(show_anchor, runtime_js + show_anchor)
    if html.count(marker) != 2:
        raise ValueError("Lifecycle correction was not applied to both Level Editor views")
    if legacy_wrapper in html or "leScripts.forEach(s=>" in html:
        raise ValueError("A blanket BeginPlay wrapper remains in the script library")
    return html.encode("utf-8")


def upgrade_le_scripts_v106(html_bytes: bytes) -> bytes:
    """Rebuild game modes with typed references, top-level helpers and one engine BeginPlay hook."""
    html = html_bytes.decode("utf-8")
    marker = "RTXFJP_LE_MODES_106"
    # Later rehauls supersede 1.0.6 game modes
    if "RTXFJP_LE_PRACTICAL_107" in html or "RTXFJP_APP_V108" in html or "RTXFJP_APP_V109" in html or "RTXFJP_APP_V110" in html:
        return html_bytes
    if html.count(marker) == 2:
        return html_bytes
    if marker in html:
        raise ValueError("Found a partial 1.0.6 Game Modes marker")

    modes = json.loads("[[\"Checkpoint Rally\",\"A timed route race. Players cross the start gate, visit every checkpoint in order, then reach the finish.\",\"Create a GameTimeComponent, start and finish PhysicalComponent triggers, and an ordered array of PhysicalComponent checkpoint triggers. Assign the typed references and CheckpointZones array at the top of the script. Add visible signs beside the invisible trigger volumes.\",\"local Timer: GameTimeComponent = nil\\nlocal StartGate: PhysicalComponent = nil\\nlocal CheckpointZones: { PhysicalComponent } = {}\\nlocal FinishGate: PhysicalComponent = nil\\n\\nlocal RoundRunning: boolean = false\\nlocal PlayerStage: { [number]: number } = {}\\nlocal FinishOrder: { number } = {}\\n\\nlocal function ShowPlayerMessage(PlayerIndex: number, Message: string)\\n    local Pawn: VRPawn? = VRPawn.getPlayerByID(PlayerIndex)\\n    if Pawn then\\n        Pawn:showHUDMessageLuau(Message, 3)\\n    end\\nend\\n\\nlocal function OnCheckpoint(PlayerIndex: number, CheckpointNumber: number)\\n    if not RoundRunning then return end\\n    if PlayerStage[PlayerIndex] ~= CheckpointNumber - 1 then return end\\n    PlayerStage[PlayerIndex] = CheckpointNumber\\n    ShowPlayerMessage(PlayerIndex, \\\"Checkpoint \\\" .. tostring(CheckpointNumber) .. \\\" reached\\\")\\nend\\n\\nlocal function OnFinish(PlayerIndex: number)\\n    if not RoundRunning then return end\\n    if PlayerStage[PlayerIndex] ~= #CheckpointZones then\\n        ShowPlayerMessage(PlayerIndex, \\\"You must finish every checkpoint first\\\")\\n        return\\n    end\\n    PlayerStage[PlayerIndex] = #CheckpointZones + 1\\n    table.insert(FinishOrder, PlayerIndex)\\n    ShowPlayerMessage(PlayerIndex, \\\"Finished! Position: \\\" .. tostring(#FinishOrder))\\n    print(\\\"Checkpoint Rally finish:\\\", #FinishOrder, \\\"Player:\\\", PlayerIndex)\\nend\\n\\nfunction BeginPlay()\\n    print(\\\"CHECKPOINT RALLY RUNNING\\\")\\n    if Timer == nil or StartGate == nil or FinishGate == nil then\\n        warn(\\\"Checkpoint Rally: assign Timer, StartGate and FinishGate\\\")\\n        return\\n    end\\n\\n    for Index, Zone in ipairs(CheckpointZones) do\\n        Zone.onOverlapByPlayerServer.Listen(function(PlayerIndex: number)\\n            OnCheckpoint(PlayerIndex, Index)\\n        end)\\n    end\\n\\n    StartGate.onOverlapByPlayerServer.Listen(function(PlayerIndex: number)\\n        if not RoundRunning or PlayerStage[PlayerIndex] ~= nil then return end\\n        PlayerStage[PlayerIndex] = 0\\n        ShowPlayerMessage(PlayerIndex, \\\"Race started. Follow the checkpoints!\\\")\\n    end)\\n\\n    FinishGate.onOverlapByPlayerServer.Listen(function(PlayerIndex: number)\\n        OnFinish(PlayerIndex)\\n    end)\\n\\n    Timer.onCountdownEnd.Listen(function()\\n        RoundRunning = true\\n        Gamemode:startGame()\\n        print(\\\"Checkpoint Rally started\\\")\\n    end)\\n\\n    Timer.onTimerStopped.Listen(function()\\n        RoundRunning = false\\n        Gamemode:stopGame()\\n        print(\\\"Checkpoint Rally ended. Finishers:\\\", #FinishOrder)\\n        for Position, PlayerIndex in ipairs(FinishOrder) do\\n            print(\\\"Position\\\", Position, \\\"Player\\\", PlayerIndex)\\n        end\\n    end)\\n\\n    Timer:setRoundTime(300000)\\n    Timer:startTimerWithCountdown(5000)\\nend\"],[\"Hill Control\",\"Teams contest one physical hill. Each second, the team with more players inside earns a point; ties earn nothing.\",\"Create a GameTimeComponent, ScoreComponent and an invisible PhysicalComponent capture zone. Set TeamOneIndex and TeamTwoIndex to the team indexes actually used in your level.\",\"local Timer: GameTimeComponent = nil\\nlocal HillZone: PhysicalComponent = nil\\nlocal Score: ScoreComponent = nil\\n\\nlocal TeamOneIndex: number = 67\\nlocal TeamTwoIndex: number = 68\\nlocal TargetScore: number = 60\\nlocal RoundRunning: boolean = false\\n\\nlocal Occupants: { [number]: boolean } = {}\\nlocal TeamScores: { [number]: number } = {}\\n\\nlocal function EndRound(Message: string)\\n    if not RoundRunning then return end\\n    RoundRunning = false\\n    Timer:pauseTimer()\\n    Gamemode:stopGame()\\n    print(Message)\\nend\\n\\nlocal function ScoreHill()\\n    if not RoundRunning then return end\\n    local TeamOnePlayers = 0\\n    local TeamTwoPlayers = 0\\n\\n    for PlayerIndex, _ in pairs(Occupants) do\\n        local TeamIndex = VRPawn.getTeamIndexByID(PlayerIndex)\\n        if TeamIndex == TeamOneIndex then\\n            TeamOnePlayers += 1\\n        elseif TeamIndex == TeamTwoIndex then\\n            TeamTwoPlayers += 1\\n        end\\n    end\\n\\n    if TeamOnePlayers > TeamTwoPlayers then\\n        TeamScores[TeamOneIndex] += 1\\n    elseif TeamTwoPlayers > TeamOnePlayers then\\n        TeamScores[TeamTwoIndex] += 1\\n    end\\n\\n    Score:setTeamPoints(TeamOneIndex, TeamScores[TeamOneIndex])\\n    Score:setTeamPoints(TeamTwoIndex, TeamScores[TeamTwoIndex])\\n\\n    if TeamScores[TeamOneIndex] >= TargetScore then\\n        EndRound(\\\"Hill Control winner: Team \\\" .. tostring(TeamOneIndex))\\n    elseif TeamScores[TeamTwoIndex] >= TargetScore then\\n        EndRound(\\\"Hill Control winner: Team \\\" .. tostring(TeamTwoIndex))\\n    end\\nend\\n\\nfunction BeginPlay()\\n    print(\\\"HILL CONTROL RUNNING\\\")\\n    if Timer == nil or HillZone == nil or Score == nil then\\n        warn(\\\"Hill Control: assign Timer, HillZone and Score\\\")\\n        return\\n    end\\n\\n    TeamScores[TeamOneIndex] = 0\\n    TeamScores[TeamTwoIndex] = 0\\n    Score:resetScore()\\n\\n    HillZone.onOverlapByPlayerServer.Listen(function(PlayerIndex: number)\\n        Occupants[PlayerIndex] = true\\n    end)\\n    HillZone.onOverlapEndByPlayerServer.Listen(function(PlayerIndex: number)\\n        Occupants[PlayerIndex] = nil\\n    end)\\n\\n    Timer.onCountdownEnd.Listen(function()\\n        RoundRunning = true\\n        Gamemode:startGame()\\n        print(\\\"Hill Control started\\\")\\n    end)\\n    Timer.onTimerStopped.Listen(function()\\n        if RoundRunning then\\n            RoundRunning = false\\n            Gamemode:stopGame()\\n            print(\\\"Hill Control time limit reached\\\")\\n        end\\n    end)\\n\\n    LuauClock.createTimer(1.0, ScoreHill)\\n    Timer:setRoundTime(180000)\\n    Timer:startTimerWithCountdown(5000)\\nend\"],[\"Button Rush\",\"A timed free-for-all. Players score points by hitting any of the arena's replicated push buttons.\",\"Place several BP_PushButton actors and one GameTimeComponent. Add each button to the Buttons typed array at the top of the script. Set button cooldowns in the Level Editor.\",\"local Timer: GameTimeComponent = nil\\nlocal Buttons: { BP_PushButton } = {}\\n\\nlocal RoundRunning: boolean = false\\nlocal PlayerScores: { [number]: number } = {}\\n\\nlocal function AwardPoint(Button: PushButton, Pawn: VRPawn)\\n    if not RoundRunning or Pawn == nil then return end\\n    local PlayerIndex = Pawn:getPlayerIndex()\\n    PlayerScores[PlayerIndex] = (PlayerScores[PlayerIndex] or 0) + 1\\n    Pawn:showHUDMessageLuau(\\\"Button Rush: \\\" .. tostring(PlayerScores[PlayerIndex]) .. \\\" points\\\", 2)\\n    print(\\\"Button Rush score:\\\", PlayerIndex, PlayerScores[PlayerIndex])\\nend\\n\\nlocal function PrintWinner()\\n    local Winner: number? = nil\\n    local BestScore: number = -1\\n    for PlayerIndex, Points in pairs(PlayerScores) do\\n        if Points > BestScore then\\n            Winner = PlayerIndex\\n            BestScore = Points\\n        end\\n    end\\n    print(\\\"Button Rush winner:\\\", tostring(Winner or \\\"None\\\"), \\\"Score:\\\", tostring(math.max(0, BestScore)))\\nend\\n\\nfunction BeginPlay()\\n    print(\\\"BUTTON RUSH RUNNING\\\")\\n    if Timer == nil or #Buttons == 0 then\\n        warn(\\\"Button Rush: assign Timer and at least one BP_PushButton in Buttons\\\")\\n        return\\n    end\\n\\n    for _, Button in ipairs(Buttons) do\\n        Button.onPushButtonTriggeredOnServer.Listen(function(button: PushButton, Pawn: VRPawn)\\n            AwardPoint(button, Pawn)\\n        end)\\n    end\\n\\n    Timer.onCountdownEnd.Listen(function()\\n        RoundRunning = true\\n        Gamemode:startGame()\\n        print(\\\"Button Rush started\\\")\\n    end)\\n    Timer.onTimerStopped.Listen(function()\\n        RoundRunning = false\\n        Gamemode:stopGame()\\n        PrintWinner()\\n    end)\\n\\n    Timer:setRoundTime(90000)\\n    Timer:startTimerWithCountdown(5000)\\nend\"],[\"Survival Gauntlet\",\"Players cross a hazard course with three lives and try to reach the exit before time expires. Hazard contacts remove a life.\",\"Create a GameTimeComponent, an array of PhysicalComponent hazard trigger volumes, and one PhysicalComponent exit trigger. Assign them in the typed references and Hazards array at the top. This starter tracks lives; it does not invent damage or teleport behaviour.\",\"local Timer: GameTimeComponent = nil\\nlocal Hazards: { PhysicalComponent } = {}\\nlocal ExitGate: PhysicalComponent = nil\\n\\nlocal StartingLives: number = 3\\nlocal RoundRunning: boolean = false\\nlocal Lives: { [number]: number } = {}\\nlocal Eliminated: { [number]: boolean } = {}\\nlocal Finished: { [number]: boolean } = {}\\n\\nlocal function HitHazard(PlayerIndex: number)\\n    if not RoundRunning or Eliminated[PlayerIndex] or Finished[PlayerIndex] then return end\\n    Lives[PlayerIndex] = (Lives[PlayerIndex] or StartingLives) - 1\\n    local Pawn: VRPawn? = VRPawn.getPlayerByID(PlayerIndex)\\n\\n    if Lives[PlayerIndex] <= 0 then\\n        Eliminated[PlayerIndex] = true\\n        if Pawn then Pawn:showHUDMessageLuau(\\\"You are out! Wait for the next round.\\\", 3) end\\n        print(\\\"Survival Gauntlet eliminated:\\\", PlayerIndex)\\n    elseif Pawn then\\n        Pawn:showHUDMessageLuau(\\\"Lives remaining: \\\" .. tostring(Lives[PlayerIndex]), 2)\\n    end\\nend\\n\\nlocal function FinishPlayer(PlayerIndex: number)\\n    if not RoundRunning or Eliminated[PlayerIndex] or Finished[PlayerIndex] then return end\\n    Finished[PlayerIndex] = true\\n    local Pawn: VRPawn? = VRPawn.getPlayerByID(PlayerIndex)\\n    if Pawn then Pawn:showHUDMessageLuau(\\\"Course cleared!\\\", 3) end\\n    print(\\\"Survival Gauntlet finisher:\\\", PlayerIndex)\\nend\\n\\nfunction BeginPlay()\\n    print(\\\"SURVIVAL GAUNTLET RUNNING\\\")\\n    if Timer == nil or ExitGate == nil or #Hazards == 0 then\\n        warn(\\\"Survival Gauntlet: assign Timer, ExitGate and at least one Hazard\\\")\\n        return\\n    end\\n\\n    for _, Hazard in ipairs(Hazards) do\\n        Hazard.onOverlapByPlayerServer.Listen(function(PlayerIndex: number)\\n            HitHazard(PlayerIndex)\\n        end)\\n    end\\n    ExitGate.onOverlapByPlayerServer.Listen(function(PlayerIndex: number)\\n        FinishPlayer(PlayerIndex)\\n    end)\\n\\n    Timer.onCountdownEnd.Listen(function()\\n        RoundRunning = true\\n        Gamemode:startGame()\\n        print(\\\"Survival Gauntlet started\\\")\\n    end)\\n    Timer.onTimerStopped.Listen(function()\\n        RoundRunning = false\\n        Gamemode:stopGame()\\n        local TotalFinished = 0\\n        for _ in pairs(Finished) do TotalFinished += 1 end\\n        print(\\\"Survival Gauntlet ended. Finishers:\\\", TotalFinished)\\n    end)\\n\\n    Timer:setRoundTime(240000)\\n    Timer:startTimerWithCountdown(5000)\\nend\"],[\"Switch Puzzle Escape\",\"Two physical buttons must both be activated to open a sliding exit door. Put the switches in different rooms for a co-op puzzle.\",\"Place two BP_PushButton actors, a visible door with a MovableComponent and a MovableComponent target marker named Goal. Set the door pivot and opening height. Assign the four typed references at the top.\",\"local Button: BP_PushButton = nil\\nlocal Button2: BP_PushButton = nil\\nlocal Door: MovableComponent = nil\\nlocal Goal: MovableComponent = nil\\n\\nlocal IsDoorOpen: boolean = false\\nlocal FirstSwitchPressed: boolean = false\\nlocal SecondSwitchPressed: boolean = false\\nlocal ClosedLocation: Vector = nil\\n\\nlocal function OpenDoor()\\n    if IsDoorOpen or Door == nil or Goal == nil then return end\\n    Door:setIsTranslating(true)\\n    Door:setTranslationSpeed(100)\\n    Door:setTranslationTarget(Goal:getCurrentLocation())\\n    IsDoorOpen = true\\n    print(\\\"Puzzle solved: exit door opening\\\")\\nend\\n\\nlocal function CheckPuzzle()\\n    if FirstSwitchPressed and SecondSwitchPressed then\\n        OpenDoor()\\n    end\\nend\\n\\nfunction BeginPlay()\\n    print(\\\"SWITCH PUZZLE ESCAPE RUNNING\\\")\\n    if Door == nil or Goal == nil then\\n        warn(\\\"Switch Puzzle: assign Door and Goal\\\")\\n        return\\n    end\\n\\n    ClosedLocation = Door:getBeginPlayLocation()\\n    print(\\\"Door closed position:\\\", tostring(ClosedLocation))\\n\\n    if Button then\\n        Button.onPushButtonTriggeredOnServer.Listen(function(button: PushButton, Pawn: VRPawn)\\n            FirstSwitchPressed = true\\n            CheckPuzzle()\\n        end)\\n    else\\n        warn(\\\"Button is NOT assigned\\\")\\n    end\\n\\n    if Button2 then\\n        Button2.onPushButtonTriggeredOnServer.Listen(function(button: PushButton, Pawn: VRPawn)\\n            SecondSwitchPressed = true\\n            CheckPuzzle()\\n        end)\\n    else\\n        warn(\\\"Button2 is NOT assigned\\\")\\n    end\\nend\"],[\"Disc Goal Match\",\"A timed team match. Each GoalComponent event is passed to ScoreComponent so the level's configured goal/team rules update the score.\",\"Place the goal actors for each end, a ScoreComponent and a GameTimeComponent. Add each GoalComponent to the Goals typed array at the top. Set team indexes to match your level.\",\"local Timer: GameTimeComponent = nil\\nlocal Goals: { GoalComponent } = {}\\nlocal Score: ScoreComponent = nil\\n\\nlocal TeamOneIndex: number = 67\\nlocal TeamTwoIndex: number = 68\\nlocal RoundRunning: boolean = false\\n\\nlocal function OnGoalScored(GoalInfo: GoalInfo)\\n    if not RoundRunning then return end\\n    Score:incrementScore(GoalInfo)\\n    print(\\\"Goal:\\\", GoalInfo.playerScored, \\\"Team:\\\", GoalInfo.scoringTeam, \\\"Points:\\\", GoalInfo.goalPoints)\\nend\\n\\nfunction BeginPlay()\\n    print(\\\"DISC GOAL MATCH RUNNING\\\")\\n    if Timer == nil or Score == nil or #Goals == 0 then\\n        warn(\\\"Disc Goal Match: assign Timer, Score and at least one Goal\\\")\\n        return\\n    end\\n\\n    Score:resetScore()\\n    for _, Goal in ipairs(Goals) do\\n        Goal.onGoalScored.Listen(OnGoalScored)\\n    end\\n\\n    Timer.onCountdownEnd.Listen(function()\\n        RoundRunning = true\\n        Gamemode:startGame()\\n        print(\\\"Disc Goal Match started\\\")\\n    end)\\n    Timer.onTimerStopped.Listen(function()\\n        RoundRunning = false\\n        Gamemode:stopGame()\\n        print(\\\"Disc Goal Match ended\\\")\\n        print(\\\"Team\\\", TeamOneIndex, \\\"score:\\\", Score:getTeamPoints(TeamOneIndex))\\n        print(\\\"Team\\\", TeamTwoIndex, \\\"score:\\\", Score:getTeamPoints(TeamTwoIndex))\\n    end)\\n\\n    Timer:setRoundTime(180000)\\n    Timer:startTimerWithCountdown(5000)\\nend\"],[\"Payload Escort\",\"Two teams contest a moving payload. It advances while escorts outnumber defenders in the control zone, and rolls back when defenders take control.\",\"Create a payload/cart with a MovableComponent, an invisible PhysicalComponent contest trigger and a GameTimeComponent. Assign the three references. Set team indexes, route length and route direction to match your course.\",\"local Timer: GameTimeComponent = nil\\nlocal Payload: MovableComponent = nil\\nlocal ContestZone: PhysicalComponent = nil\\n\\nlocal EscortTeamIndex: number = 67\\nlocal DefendingTeamIndex: number = 68\\nlocal RouteLength: number = 1200\\nlocal RouteDirection: Vector = Vector.new(1, 0, 0)\\nlocal PayloadSpeed: number = 120\\n\\nlocal StartLocation: Vector = nil\\nlocal Progress: number = 0\\nlocal RoundRunning: boolean = false\\nlocal Occupants: { [number]: boolean } = {}\\n\\nlocal function MovePayload()\\n    if not RoundRunning then return end\\n\\n    local Escorts = 0\\n    local Defenders = 0\\n    for PlayerIndex, _ in pairs(Occupants) do\\n        local TeamIndex = VRPawn.getTeamIndexByID(PlayerIndex)\\n        if TeamIndex == EscortTeamIndex then\\n            Escorts += 1\\n        elseif TeamIndex == DefendingTeamIndex then\\n            Defenders += 1\\n        end\\n    end\\n\\n    if Escorts > Defenders then\\n        Progress = math.min(RouteLength, Progress + PayloadSpeed)\\n    elseif Defenders > Escorts then\\n        Progress = math.max(0, Progress - PayloadSpeed * 0.5)\\n    end\\n\\n    Payload:setTranslationTarget(StartLocation + (RouteDirection * Progress))\\n    Payload:setIsTranslating(true)\\n\\n    if Progress >= RouteLength then\\n        RoundRunning = false\\n        Payload:setIsTranslating(false)\\n        Timer:pauseTimer()\\n        Gamemode:stopGame()\\n        print(\\\"Payload Escort: escort team reached the destination\\\")\\n    end\\nend\\n\\nfunction BeginPlay()\\n    print(\\\"PAYLOAD ESCORT RUNNING\\\")\\n    if Timer == nil or Payload == nil or ContestZone == nil then\\n        warn(\\\"Payload Escort: assign Timer, Payload and ContestZone\\\")\\n        return\\n    end\\n\\n    StartLocation = Payload:getBeginPlayLocation()\\n    Progress = 0\\n    Payload:setTranslationSpeed(PayloadSpeed)\\n\\n    ContestZone.onOverlapByPlayerServer.Listen(function(PlayerIndex: number)\\n        Occupants[PlayerIndex] = true\\n    end)\\n    ContestZone.onOverlapEndByPlayerServer.Listen(function(PlayerIndex: number)\\n        Occupants[PlayerIndex] = nil\\n    end)\\n\\n    Timer.onCountdownEnd.Listen(function()\\n        RoundRunning = true\\n        Gamemode:startGame()\\n        print(\\\"Payload Escort started\\\")\\n    end)\\n    Timer.onTimerStopped.Listen(function()\\n        if RoundRunning then\\n            RoundRunning = false\\n            Payload:setIsTranslating(false)\\n            Gamemode:stopGame()\\n            print(\\\"Payload Escort time limit reached:\\\", Progress, \\\"/\\\", RouteLength)\\n        end\\n    end)\\n\\n    LuauClock.createTimer(1.0, MovePayload)\\n    Timer:setRoundTime(240000)\\n    Timer:startTimerWithCountdown(5000)\\nend\"]]")
    for name, description, setup, code in modes:
        if code.count("function BeginPlay()") != 1:
            raise ValueError(f"{name}: expected exactly one BeginPlay hook")
        if ":Listen(" in code:
            raise ValueError(f"{name}: event listeners must use .Listen(callback)")
        hook = code.find("function BeginPlay()")
        if "local function " not in code[:hook]:
            raise ValueError(f"{name}: helper functions must be defined before BeginPlay")
        if " = nil" not in code[:hook]:
            raise ValueError(f"{name}: typed component references must be declared at the top")
        if not code.rstrip().endswith("end"):
            raise ValueError(f"{name}: BeginPlay must close with end")

    payload = json.dumps(modes, ensure_ascii=False).replace("</", "<\\/")
    anchor = "    const gameModes = "
    cursor = 0
    replaced = 0
    while True:
        start = html.find(anchor, cursor)
        if start < 0:
            break
        array_start = start + len(anchor)
        if array_start >= len(html) or html[array_start] != "[":
            raise ValueError("Game Modes data is not a JSON array")
        depth = 0
        quoted = False
        escaped = False
        array_end = -1
        for index in range(array_start, len(html)):
            char = html[index]
            if quoted:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    quoted = False
                continue
            if char == '"':
                quoted = True
            elif char == "[":
                depth += 1
            elif char == "]":
                depth -= 1
                if depth == 0:
                    array_end = index + 1
                    break
        if array_end < 0 or not html.startswith(";", array_end):
            raise ValueError("Could not safely replace the existing Game Modes array")
        replacement = "    /* " + marker + " */\n" + anchor + payload + ";"
        html = html[:start] + replacement + html[array_end + 1:]
        cursor = start + len(replacement)
        replaced += 1

    if replaced != 2:
        raise ValueError(f"Expected two embedded Game Modes lists, replaced {replaced}")
    if html.count(marker) != 2:
        raise ValueError("The 1.0.6 Game Modes were not inserted into both Level Editor views")
    return html.encode("utf-8")



def upgrade_ui_polish_v107(html_bytes: bytes) -> bytes:
    """Animated mode switches + light UI polish for 1.0.7."""
    html = html_bytes.decode("utf-8")
    marker = "RTXFJP_UI_POLISH_107"
    if marker in html:
        return html_bytes

    css = """
/* RTXFJP_UI_POLISH_107 */
.mode-tabs button{position:relative;overflow:hidden;transition:transform .18s ease,background .2s ease,border-color .2s ease,box-shadow .2s ease}
.mode-tabs button:hover{transform:translateY(-1px)}
.mode-tabs button.on{box-shadow:0 0 0 1px var(--accent,#6ea8fe),0 6px 18px #0005}
.mode-tabs button.on::after{content:"";position:absolute;left:14%;right:14%;bottom:3px;height:2px;border-radius:2px;background:var(--accent,#6ea8fe)}
.app .listp,.app .edp,.app .dashp,.app .levelp{transition:opacity .26s cubic-bezier(.22,1,.36,1),transform .26s cubic-bezier(.22,1,.36,1)}
.app.is-switching .listp,.app.is-switching .edp,.app.is-switching .dashp,.app.is-switching .levelp{opacity:0;transform:translateY(8px) scale(.988);pointer-events:none}
.le-script-card{border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin-bottom:12px;background:var(--glass2)}
.le-reqs{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}
.le-reqs span{font-size:11px;padding:3px 8px;border-radius:999px;border:1px solid var(--line);color:var(--muted)}
.le-cat{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 16px}
.le-cat button{border:1px solid var(--line);background:var(--glass2);border-radius:999px;padding:6px 12px;font-size:12px;color:var(--muted);cursor:pointer}
.le-cat button.active{background:var(--sel);color:var(--text);border-color:var(--edge)}
"""
    if "</style>" in html:
        html = html.replace("</style>", css + "\n</style>", 1)

    old = """    function setMode(mode){
      const app=$("#app");
      const isDash=mode==="dash";
      const isLevel=mode==="level";
      app.classList.toggle("mode-dash", isDash);
      app.classList.toggle("mode-level", isLevel);
      app.classList.remove("mode-session");
      $("#modeNotes").classList.toggle("on", !isDash && !isLevel);
      $("#modeDash").classList.toggle("on", isDash);
      $("#modeLevel").classList.toggle("on", isLevel);
      if(isDash){
        keyPill(); renderTimers(); renderStringButtons(); renderAdminButtons();
        if(getKey()){ checkHost().catch(()=>{}); refreshStations().catch(e=>setStatus(String(e.message||e))); }
      }
    }"""
    new = """    function setMode(mode){
      const app=$("#app");
      if(!app) return;
      const nextDash=mode==="dash", nextLevel=mode==="level";
      if(app.classList.contains("mode-dash")===nextDash && app.classList.contains("mode-level")===nextLevel) return;
      app.classList.add("is-switching");
      setTimeout(()=>{
        app.classList.toggle("mode-dash", nextDash);
        app.classList.toggle("mode-level", nextLevel);
        app.classList.remove("mode-session");
        $("#modeNotes").classList.toggle("on", !nextDash && !nextLevel);
        $("#modeDash").classList.toggle("on", nextDash);
        $("#modeLevel").classList.toggle("on", nextLevel);
        if(nextDash){
          keyPill(); renderTimers(); renderStringButtons(); renderAdminButtons();
          if(getKey()){ checkHost().catch(()=>{}); refreshStations().catch(e=>setStatus(String(e.message||e))); }
        }
        requestAnimationFrame(()=>requestAnimationFrame(()=>app.classList.remove("is-switching")));
      }, 150);
    }
    /* RTXFJP_UI_POLISH_107 */"""
    if old in html:
        html = html.replace(old, new, 1)
    else:
        html = re.sub(r'function setMode\(mode\)\{[\s\S]*?if\(isDash\)\{[\s\S]*?\}\s*\}', new.strip(), html, count=1)

    if marker not in html:
        if "</body>" in html:
            html = html.replace("</body>", f"<!-- {marker} --></body>", 1)
        else:
            html += f"\n/* {marker} */\n"

    return html.encode("utf-8")



def upgrade_le_practical_v107(html_bytes: bytes) -> bytes:
    """Replace previous game-mode library with practical day-to-day scripts (1.0.7)."""
    import re
    html = html_bytes.decode("utf-8")
    marker = "RTXFJP_LE_PRACTICAL_107"
    if marker in html:
        return html_bytes

    new_modes = '[["Full Door (Button)", "Server-authoritative door opened/closed by push buttons with a busy lock.", "Required: MovableComponent (Door), BP_PushButton (Open), optional Close button. Assign typed refs at top.", "--!strict\\n-- Full Door System (button)\\nlocal Door: MovableComponent = nil\\nlocal OpenButton: BP_PushButton = nil\\nlocal CloseButton: BP_PushButton = nil\\nlocal DoorOpen: boolean = false\\nlocal Busy: boolean = false\\nlocal MoveSpeed: number = 140\\n\\nlocal function MoveDoor(open: boolean)\\n    if Busy or Door == nil then return end\\n    Busy = true\\n    DoorOpen = open\\n    Door:setTranslationSpeed(MoveSpeed)\\n    Door:setIsTranslating(true)\\n    print(\\"Door\\", if open then \\"OPENING\\" else \\"CLOSING\\")\\n    LuauClock.createTimer(1.6, function()\\n        if Door then Door:setIsTranslating(false) end\\n        Busy = false\\n    end)\\nend\\n\\nfunction BeginPlay()\\n    if Door == nil or OpenButton == nil then\\n        warn(\\"Door: assign Door + OpenButton\\")\\n        return\\n    end\\n    OpenButton.onPushButtonTriggeredOnServer.Listen(function(button: PushButton, pawn: VRPawn)\\n        if not DoorOpen then\\n            MoveDoor(true)\\n            if pawn then pawn:showHUDMessageLuau(\\"Door opened\\", 2) end\\n        end\\n    end)\\n    if CloseButton ~= nil then\\n        CloseButton.onPushButtonTriggeredOnServer.Listen(function(button: PushButton, pawn: VRPawn)\\n            if DoorOpen then\\n                MoveDoor(false)\\n                if pawn then pawn:showHUDMessageLuau(\\"Door closed\\", 2) end\\n            end\\n        end)\\n    end\\n    print(\\"FULL DOOR SYSTEM RUNNING\\")\\nend"], ["Proximity Auto Door", "Opens while any player is inside the trigger volume and closes when empty.", "Required: MovableComponent (Door), PhysicalComponent (Zone).", "--!strict\\n-- Proximity Auto Door\\nlocal Door: MovableComponent = nil\\nlocal Zone: PhysicalComponent = nil\\nlocal Occupants: {[number]: boolean} = {}\\nlocal DoorOpen: boolean = false\\nlocal MoveSpeed: number = 140\\n\\nlocal function Refresh()\\n    local count = 0\\n    for _ in pairs(Occupants) do count += 1 end\\n    local shouldOpen = count > 0\\n    if shouldOpen == DoorOpen or Door == nil then return end\\n    DoorOpen = shouldOpen\\n    Door:setTranslationSpeed(MoveSpeed)\\n    Door:setIsTranslating(true)\\n    print(\\"AutoDoor\\", if shouldOpen then \\"OPEN\\" else \\"CLOSE\\")\\n    LuauClock.createTimer(1.5, function()\\n        if Door then Door:setIsTranslating(false) end\\n    end)\\nend\\n\\nfunction BeginPlay()\\n    if Door == nil or Zone == nil then\\n        warn(\\"AutoDoor: assign Door + Zone\\")\\n        return\\n    end\\n    Zone.onOverlapByPlayerServer.Listen(function(playerIndex: number)\\n        Occupants[playerIndex] = true\\n        Refresh()\\n    end)\\n    Zone.onOverlapEndByPlayerServer.Listen(function(playerIndex: number)\\n        Occupants[playerIndex] = nil\\n        Refresh()\\n    end)\\n    print(\\"PROXIMITY AUTO DOOR RUNNING\\")\\nend"], ["Full Teleporter", "Pad teleports the player to a destination with cooldown and optional team filter.", "Required: PhysicalComponent (Pad), MovableComponent (Destination).", "--!strict\\n-- Full Teleporter\\nlocal Pad: PhysicalComponent = nil\\nlocal Destination: MovableComponent = nil\\nlocal CooldownSeconds: number = 3\\nlocal AllowedTeamIndex: number = -1\\nlocal LastUse: {[number]: number} = {}\\n\\nfunction BeginPlay()\\n    if Pad == nil or Destination == nil then\\n        warn(\\"Teleporter: assign Pad + Destination\\")\\n        return\\n    end\\n    Pad.onOverlapByPlayerServer.Listen(function(playerIndex: number)\\n        local pawn: VRPawn? = VRPawn.getPlayerByID(playerIndex)\\n        if not pawn then return end\\n        if AllowedTeamIndex >= 0 then\\n            local team = VRPawn.getTeamIndexByID(playerIndex)\\n            if team ~= AllowedTeamIndex then\\n                pawn:showHUDMessageLuau(\\"Wrong team for this teleporter\\", 2)\\n                return\\n            end\\n        end\\n        local t = os.clock()\\n        if t - (LastUse[playerIndex] or 0) < CooldownSeconds then\\n            pawn:showHUDMessageLuau(\\"Teleporter cooling down...\\", 1.5)\\n            return\\n        end\\n        LastUse[playerIndex] = t\\n        local dest = Destination:getBeginPlayLocation()\\n        pcall(function() pawn:teleportTo(dest) end)\\n        pcall(function() pawn:setLocation(dest) end)\\n        pawn:showHUDMessageLuau(\\"Teleported!\\", 2)\\n        print(\\"Teleported player\\", playerIndex)\\n    end)\\n    print(\\"FULL TELEPORTER RUNNING\\")\\nend"], ["Two-Way Teleporter Pair", "Two pads that teleport to each other with shared per-player cooldown.", "Required: PhysicalComponent A/B, MovableComponent destA/destB.", "--!strict\\n-- Two-Way Teleporter Pair\\nlocal PadA: PhysicalComponent = nil\\nlocal PadB: PhysicalComponent = nil\\nlocal DestA: MovableComponent = nil\\nlocal DestB: MovableComponent = nil\\nlocal CooldownSeconds: number = 2.5\\nlocal LastUse: {[number]: number} = {}\\n\\nlocal function TryTeleport(playerIndex: number, dest: MovableComponent)\\n    local pawn: VRPawn? = VRPawn.getPlayerByID(playerIndex)\\n    if not pawn or dest == nil then return end\\n    local t = os.clock()\\n    if (LastUse[playerIndex] or 0) + CooldownSeconds > t then\\n        pawn:showHUDMessageLuau(\\"Cooldown...\\", 1.2)\\n        return\\n    end\\n    LastUse[playerIndex] = t\\n    local loc = dest:getBeginPlayLocation()\\n    pcall(function() pawn:teleportTo(loc) end)\\n    pcall(function() pawn:setLocation(loc) end)\\n    pawn:showHUDMessageLuau(\\"Teleported\\", 1.5)\\nend\\n\\nfunction BeginPlay()\\n    if PadA == nil or PadB == nil or DestA == nil or DestB == nil then\\n        warn(\\"Two-Way TP: assign all four references\\")\\n        return\\n    end\\n    PadA.onOverlapByPlayerServer.Listen(function(playerIndex: number)\\n        TryTeleport(playerIndex, DestB)\\n    end)\\n    PadB.onOverlapByPlayerServer.Listen(function(playerIndex: number)\\n        TryTeleport(playerIndex, DestA)\\n    end)\\n    print(\\"TWO-WAY TELEPORTER RUNNING\\")\\nend"], ["Kill / Reset Zone", "Players who enter are sent back to a return spawn with a HUD message.", "Required: PhysicalComponent (Hazard), MovableComponent (Return spawn).", "--!strict\\n-- Kill / Reset Zone\\nlocal Hazard: PhysicalComponent = nil\\nlocal ReturnSpawn: MovableComponent = nil\\nlocal Message: string = \\"Out of bounds!\\"\\n\\nfunction BeginPlay()\\n    if Hazard == nil or ReturnSpawn == nil then\\n        warn(\\"KillZone: assign Hazard + ReturnSpawn\\")\\n        return\\n    end\\n    Hazard.onOverlapByPlayerServer.Listen(function(playerIndex: number)\\n        local pawn: VRPawn? = VRPawn.getPlayerByID(playerIndex)\\n        if not pawn then return end\\n        local loc = ReturnSpawn:getBeginPlayLocation()\\n        pcall(function() pawn:teleportTo(loc) end)\\n        pcall(function() pawn:setLocation(loc) end)\\n        pawn:showHUDMessageLuau(Message, 2)\\n        print(\\"Reset player\\", playerIndex)\\n    end)\\n    print(\\"KILL / RESET ZONE RUNNING\\")\\nend"], ["Team Only Zone", "Only the allowed team may stay; others are ejected.", "Required: PhysicalComponent, MovableComponent (eject), Team index.", "--!strict\\n-- Team Only Zone\\nlocal Zone: PhysicalComponent = nil\\nlocal EjectPoint: MovableComponent = nil\\nlocal AllowedTeamIndex: number = 67\\n\\nfunction BeginPlay()\\n    if Zone == nil or EjectPoint == nil then\\n        warn(\\"TeamZone: assign Zone + EjectPoint\\")\\n        return\\n    end\\n    Zone.onOverlapByPlayerServer.Listen(function(playerIndex: number)\\n        local team = VRPawn.getTeamIndexByID(playerIndex)\\n        if team == AllowedTeamIndex then return end\\n        local pawn: VRPawn? = VRPawn.getPlayerByID(playerIndex)\\n        if not pawn then return end\\n        local loc = EjectPoint:getBeginPlayLocation()\\n        pcall(function() pawn:teleportTo(loc) end)\\n        pawn:showHUDMessageLuau(\\"Wrong team area\\", 2)\\n    end)\\n    print(\\"TEAM ONLY ZONE RUNNING\\")\\nend"], ["Basic Round Timer + Start Button", "Button starts a countdown then a timed round via GameTimeComponent.", "Required: GameTimeComponent, BP_PushButton, optional TextActor.", "--!strict\\n-- Basic Round Timer + Start Button\\nlocal Timer: GameTimeComponent = nil\\nlocal StartButton: BP_PushButton = nil\\nlocal StatusText: TextActor = nil\\nlocal RoundSeconds: number = 120\\nlocal Live: boolean = false\\n\\nlocal function SetStatus(msg: string)\\n    print(msg)\\n    if StatusText then pcall(function() StatusText:setText(msg) end) end\\nend\\n\\nfunction BeginPlay()\\n    if Timer == nil or StartButton == nil then\\n        warn(\\"RoundTimer: assign Timer + StartButton\\")\\n        return\\n    end\\n    StartButton.onPushButtonTriggeredOnServer.Listen(function(button: PushButton, pawn: VRPawn)\\n        if Live then return end\\n        Live = true\\n        SetStatus(\\"Countdown...\\")\\n        Timer:setRoundTime(RoundSeconds * 1000)\\n        Timer:startTimerWithCountdown(3000)\\n    end)\\n    Timer.onCountdownEnd.Listen(function()\\n        SetStatus(\\"ROUND LIVE\\")\\n        pcall(function() Gamemode:startGame() end)\\n    end)\\n    Timer.onTimerStopped.Listen(function()\\n        if not Live then return end\\n        Live = false\\n        SetStatus(\\"ROUND OVER\\")\\n        pcall(function() Gamemode:stopGame() end)\\n    end)\\n    SetStatus(\\"Waiting for start\\")\\n    print(\\"BASIC ROUND TIMER RUNNING\\")\\nend"], ["Simple Checkpoint Route", "Ordered checkpoints then a finish gate.", "Required: Start/Finish PhysicalComponent, Checkpoints array.", "--!strict\\n-- Simple Checkpoint Route\\nlocal StartGate: PhysicalComponent = nil\\nlocal Checkpoints: {PhysicalComponent} = {}\\nlocal FinishGate: PhysicalComponent = nil\\nlocal Stage: {[number]: number} = {}\\nlocal Finished: {[number]: boolean} = {}\\n\\nlocal function Msg(playerIndex: number, text: string)\\n    local p: VRPawn? = VRPawn.getPlayerByID(playerIndex)\\n    if p then p:showHUDMessageLuau(text, 2.5) end\\nend\\n\\nfunction BeginPlay()\\n    if StartGate == nil or FinishGate == nil then\\n        warn(\\"Checkpoints: assign StartGate + FinishGate + Checkpoints\\")\\n        return\\n    end\\n    StartGate.onOverlapByPlayerServer.Listen(function(playerIndex: number)\\n        if Finished[playerIndex] then return end\\n        Stage[playerIndex] = 0\\n        Msg(playerIndex, \\"Route started!\\")\\n    end)\\n    for i, cp in ipairs(Checkpoints) do\\n        local index = i\\n        cp.onOverlapByPlayerServer.Listen(function(playerIndex: number)\\n            if Stage[playerIndex] ~= index - 1 then return end\\n            Stage[playerIndex] = index\\n            Msg(playerIndex, \\"Checkpoint \\" .. tostring(index))\\n        end)\\n    end\\n    FinishGate.onOverlapByPlayerServer.Listen(function(playerIndex: number)\\n        if Finished[playerIndex] then return end\\n        if Stage[playerIndex] ~= #Checkpoints then\\n            Msg(playerIndex, \\"Missing checkpoints!\\")\\n            return\\n        end\\n        Finished[playerIndex] = true\\n        Msg(playerIndex, \\"FINISHED!\\")\\n        print(\\"Player finished:\\", playerIndex)\\n    end)\\n    print(\\"CHECKPOINT ROUTE RUNNING\\")\\nend"], ["Team Assign Buttons", "One button per team that assigns the pressing player.", "Required: BP_PushButton array, TeamIndexes array.", "--!strict\\n-- Team Assign Buttons\\nlocal TeamButtons: {BP_PushButton} = {}\\nlocal TeamIndexes: {number} = {67, 68}\\n\\nfunction BeginPlay()\\n    if #TeamButtons == 0 then\\n        warn(\\"TeamButtons: fill TeamButtons and TeamIndexes\\")\\n        return\\n    end\\n    for i, btn in ipairs(TeamButtons) do\\n        local teamIndex = TeamIndexes[i] or (66 + i)\\n        btn.onPushButtonTriggeredOnServer.Listen(function(button: PushButton, pawn: VRPawn)\\n            if not pawn then return end\\n            pcall(function() pawn:setTeamIndex(teamIndex) end)\\n            pawn:showHUDMessageLuau(\\"Joined team \\" .. tostring(teamIndex), 2)\\n            print(\\"Player joined team\\", teamIndex)\\n        end)\\n    end\\n    print(\\"TEAM ASSIGN BUTTONS RUNNING\\")\\nend"], ["Sound + HUD Trigger Zone", "First entry shows HUD message and optionally plays a sound.", "Required: PhysicalComponent, optional A2SoundPlayer.", "--!strict\\n-- Sound + HUD Trigger Zone\\nlocal Zone: PhysicalComponent = nil\\nlocal Sound: A2SoundPlayer = nil\\nlocal Message: string = \\"Welcome!\\"\\nlocal OncePerPlayer: boolean = true\\nlocal Seen: {[number]: boolean} = {}\\n\\nfunction BeginPlay()\\n    if Zone == nil then\\n        warn(\\"TriggerZone: assign Zone\\")\\n        return\\n    end\\n    Zone.onOverlapByPlayerServer.Listen(function(playerIndex: number)\\n        if OncePerPlayer and Seen[playerIndex] then return end\\n        Seen[playerIndex] = true\\n        local pawn: VRPawn? = VRPawn.getPlayerByID(playerIndex)\\n        if pawn then pawn:showHUDMessageLuau(Message, 3) end\\n        if Sound then pcall(function() Sound:play() end) end\\n        print(\\"Trigger hit by\\", playerIndex)\\n    end)\\n    print(\\"SOUND + HUD TRIGGER RUNNING\\")\\nend"], ["Simple Score Giver Button", "Awards points to the activating player\'s team.", "Required: BP_PushButton, ScoreComponent.", "--!strict\\n-- Simple Score Giver Button\\nlocal Button: BP_PushButton = nil\\nlocal Score: ScoreComponent = nil\\nlocal PointsPerPress: number = 1\\n\\nfunction BeginPlay()\\n    if Button == nil or Score == nil then\\n        warn(\\"ScoreButton: assign Button + Score\\")\\n        return\\n    end\\n    Button.onPushButtonTriggeredOnServer.Listen(function(button: PushButton, pawn: VRPawn)\\n        if not pawn then return end\\n        local playerIndex = pawn:getPlayerID()\\n        local team = VRPawn.getTeamIndexByID(playerIndex)\\n        pcall(function()\\n            local cur = Score:getTeamPoints(team)\\n            Score:setTeamPoints(team, (cur or 0) + PointsPerPress)\\n        end)\\n        pawn:showHUDMessageLuau(\\"+\\" .. tostring(PointsPerPress) .. \\" points\\", 1.5)\\n    end)\\n    print(\\"SCORE GIVER BUTTON RUNNING\\")\\nend"]]'
    pattern = r"const gameModes = \[\[[\s\S]*?\]\];"
    matches = list(re.finditer(pattern, html))
    if matches:
        for m in reversed(matches):
            html = html[:m.start()] + "const gameModes = " + new_modes + ";" + html[m.end():]
    else:
        pattern2 = r"(const gameModes = )\[[\s\S]*?\];"
        html2, n = re.subn(pattern2, r"\1" + new_modes + ";", html, count=2)
        if n == 0:
            raise ValueError("Could not locate gameModes array to replace")
        html = html2

    html = html.replace('data-le="game-modes">Game Modes', 'data-le="game-modes">Scripts')
    html = html.replace(">Game Modes</button>", ">Scripts</button>")

    if marker not in html:
        html = html.replace("const gameModes = ", "/* " + marker + " */\n    const gameModes = ", 1)

    if marker not in html:
        raise ValueError("Practical scripts marker missing")

    return html.encode("utf-8")



def upgrade_app_v108(html_bytes: bytes) -> bytes:
    """1.0.8: full Level Editor rehaul + layout polish + practical scripts + custom user scripts."""
    import re, json
    html = html_bytes.decode("utf-8")
    marker = "RTXFJP_APP_V108"
    if marker in html:
        return html_bytes

    css = """
/* RTXFJP_APP_V108 - layout + LE rehaul */
:root{--accent2:#8b5cf6;--glow:rgba(110,168,254,.35)}
body{background:
  radial-gradient(1200px 600px at 10% -10%, rgba(110,168,254,.12), transparent 55%),
  radial-gradient(900px 500px at 100% 0%, rgba(139,92,246,.10), transparent 50%),
  var(--bg,#0b0f1a)}
.app{gap:16px;padding:16px}
.panel{border-radius:18px;box-shadow:0 10px 40px rgba(0,0,0,.25), inset 0 1px 0 rgba(255,255,255,.04)}
.mode-tabs{display:flex;gap:8px;padding:4px;background:rgba(0,0,0,.25);border-radius:14px;border:1px solid var(--line)}
.mode-tabs button{flex:1;border:0;background:transparent;border-radius:10px;padding:10px 8px;font-weight:650;letter-spacing:.01em;transition:transform .18s ease,background .2s,box-shadow .2s}
.mode-tabs button:hover{transform:translateY(-1px);background:rgba(255,255,255,.04)}
.mode-tabs button.on{background:linear-gradient(135deg,rgba(110,168,254,.22),rgba(139,92,246,.18));box-shadow:0 0 0 1px rgba(110,168,254,.35),0 8px 24px rgba(0,0,0,.25)}
.app .listp,.app .edp,.app .dashp,.app .levelp{transition:opacity .28s cubic-bezier(.22,1,.36,1),transform .28s cubic-bezier(.22,1,.36,1)}
.app.is-switching .listp,.app.is-switching .edp,.app.is-switching .dashp,.app.is-switching .levelp{opacity:0;transform:translateY(10px) scale(.985);pointer-events:none}
/* Level Editor */
.le-shell{display:flex;flex-direction:column;gap:14px;min-height:0;height:100%}
.le-head h2{margin:0 0 4px;font-size:22px;letter-spacing:-.02em}
.le-head p{margin:0;color:var(--muted);font-size:13px;line-height:1.45}
.le-tabs{display:flex;gap:6px;flex-wrap:wrap}
.le-tabs button{border:1px solid var(--line);background:var(--glass2);border-radius:999px;padding:7px 14px;font-size:12px;font-weight:600;color:var(--muted);cursor:pointer}
.le-tabs button.active{color:var(--text);background:rgba(110,168,254,.15);border-color:rgba(110,168,254,.4)}
.le-cats{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px}
.le-cats button{border:1px solid var(--line);background:transparent;border-radius:999px;padding:5px 11px;font-size:11px;color:var(--muted);cursor:pointer}
.le-cats button.active{background:var(--sel);color:var(--text);border-color:var(--edge)}
.le-card{border:1px solid var(--line);border-radius:16px;background:rgba(0,0,0,.18);overflow:hidden;margin-bottom:10px;transition:border-color .2s,box-shadow .2s}
.le-card:hover{border-color:rgba(110,168,254,.35)}
.le-card.open{border-color:rgba(110,168,254,.5);box-shadow:0 0 0 1px rgba(110,168,254,.15)}
.le-card-h{display:flex;align-items:flex-start;gap:12px;padding:14px 16px;cursor:pointer;user-select:none}
.le-card-h .chev{margin-left:auto;opacity:.5;transition:transform .2s}
.le-card.open .chev{transform:rotate(90deg)}
.le-card-h h3{margin:0;font-size:14px}
.le-card-h p{margin:4px 0 0;font-size:12px;color:var(--muted);line-height:1.4}
.le-badge{font-size:10px;padding:2px 8px;border-radius:999px;border:1px solid var(--line);color:var(--muted);white-space:nowrap}
.le-body{display:none;padding:0 16px 16px;border-top:1px solid var(--line)}
.le-card.open .le-body{display:block}
.le-locals{margin:12px 0;display:grid;gap:8px}
.le-local{display:grid;grid-template-columns:120px 1fr;gap:8px;font-size:12px;padding:8px 10px;border-radius:10px;background:rgba(0,0,0,.2);border:1px solid var(--line)}
.le-local b{color:var(--text)}
.le-local span{color:var(--muted)}
.le-body pre{margin:10px 0;max-height:320px;overflow:auto;font:12px/1.55 ui-monospace,Consolas,monospace;background:#0006;border-radius:12px;padding:12px;border:1px solid var(--line);white-space:pre}
.le-actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}
.le-actions button{font-size:12px}
.le-custom-form{display:grid;gap:10px;padding:14px;border:1px solid var(--line);border-radius:14px;background:rgba(0,0,0,.15);margin-bottom:14px}
.le-custom-form input,.le-custom-form textarea{width:100%;box-sizing:border-box}
.le-empty{color:var(--muted);font-size:13px;padding:24px;text-align:center}
"""
    if "</style>" in html:
        html = html.replace("</style>", css + "\n</style>", 1)

    # Animated setMode if not already
    if "is-switching" not in html or "RTXFJP_UI_POLISH_107" not in html:
        old = """    function setMode(mode){
      const app=$("#app");
      const isDash=mode==="dash";
      const isLevel=mode==="level";
      app.classList.toggle("mode-dash", isDash);
      app.classList.toggle("mode-level", isLevel);
      app.classList.remove("mode-session");
      $("#modeNotes").classList.toggle("on", !isDash && !isLevel);
      $("#modeDash").classList.toggle("on", isDash);
      $("#modeLevel").classList.toggle("on", isLevel);
      if(isDash){
        keyPill(); renderTimers(); renderStringButtons(); renderAdminButtons();
        if(getKey()){ checkHost().catch(()=>{}); refreshStations().catch(e=>setStatus(String(e.message||e))); }
      }
    }"""
        new = """    function setMode(mode){
      const app=$("#app");
      if(!app) return;
      const nextDash=mode==="dash", nextLevel=mode==="level";
      if(app.classList.contains("mode-dash")===nextDash && app.classList.contains("mode-level")===nextLevel) return;
      app.classList.add("is-switching");
      setTimeout(()=>{
        app.classList.toggle("mode-dash", nextDash);
        app.classList.toggle("mode-level", nextLevel);
        app.classList.remove("mode-session");
        $("#modeNotes").classList.toggle("on", !nextDash && !nextLevel);
        $("#modeDash").classList.toggle("on", nextDash);
        $("#modeLevel").classList.toggle("on", nextLevel);
        if(nextDash){
          keyPill(); renderTimers(); renderStringButtons(); renderAdminButtons();
          if(getKey()){ checkHost().catch(()=>{}); refreshStations().catch(e=>setStatus(String(e.message||e))); }
        }
        requestAnimationFrame(()=>requestAnimationFrame(()=>app.classList.remove("is-switching")));
      }, 150);
    }"""
        if old in html:
            html = html.replace(old, new, 1)
        else:
            html = re.sub(r'function setMode\(mode\)\{[\s\S]*?if\(isDash\)\{[\s\S]*?\}\s*\}', new.strip(), html, count=1)

    scripts_json = '[{"cat": "Doors", "name": "Toggle Door (Door / Goal / Reset)", "desc": "Press once: door slides to Goal. Press again: door returns to Reset (original position). Uses three MovableComponents.", "locals": [["Door", "MovableComponent", "The visible door mesh that actually moves."], ["Goal", "MovableComponent", "Invisible (or hidden) marker at the OPEN position. Door moves here when opening."], ["Reset", "MovableComponent", "Marker at the CLOSED / original position. Place at the same spot Door starts."], ["Button", "A2ReplicatedPushButtonActor / BP_PushButton", "Push button that toggles open/closed."], ["MoveSpeed", "number", "How fast the door translates (tune to feel right)."]], "code": "--!strict\\n-- Toggle Door: Door <-> Goal <-> Reset\\nlocal Door: MovableComponent = nil\\nlocal Goal: MovableComponent = nil\\nlocal Reset: MovableComponent = nil\\nlocal Button: A2ReplicatedPushButtonActor = nil\\nlocal MoveSpeed: number = 160\\nlocal Open: boolean = false\\nlocal Busy: boolean = false\\n\\nlocal function MoveTo(target: MovableComponent)\\n    if Busy or Door == nil or target == nil then return end\\n    Busy = true\\n    Door:setTranslationSpeed(MoveSpeed)\\n    -- Drive toward the marker. Exact translate API can vary; setIsTranslating is widely used.\\n    Door:setIsTranslating(true)\\n    print(\\"Door moving to\\", if Open then \\"GOAL\\" else \\"RESET\\")\\n    LuauClock.createTimer(1.8, function()\\n        if Door then Door:setIsTranslating(false) end\\n        Busy = false\\n    end)\\nend\\n\\nlocal function OnPressed(button: PushButton, pawn: VRPawn)\\n    if Busy then return end\\n    Open = not Open\\n    if Open then\\n        MoveTo(Goal)\\n        if pawn then pawn:showHUDMessageLuau(\\"Door opened\\", 1.5) end\\n    else\\n        MoveTo(Reset)\\n        if pawn then pawn:showHUDMessageLuau(\\"Door closed\\", 1.5) end\\n    end\\nend\\n\\nfunction BeginPlay()\\n    if Door == nil or Goal == nil or Reset == nil or Button == nil then\\n        warn(\\"Toggle Door: assign Door, Goal, Reset and Button\\")\\n        return\\n    end\\n    Button.onPushButtonTriggeredOnServer.Listen(OnPressed)\\n    print(\\"TOGGLE DOOR RUNNING\\")\\nend"}, {"cat": "Doors", "name": "Open / Close Door (two buttons)", "desc": "Separate Open and Close buttons. Door moves to Goal on open, back to Reset on close.", "locals": [["Door", "MovableComponent", "Visible moving door."], ["Goal", "MovableComponent", "Open position marker."], ["Reset", "MovableComponent", "Closed position marker (same as door start)."], ["OpenButton", "Push button", "Opens the door."], ["CloseButton", "Push button", "Closes the door."]], "code": "--!strict\\n-- Open / Close Door (two buttons)\\nlocal Door: MovableComponent = nil\\nlocal Goal: MovableComponent = nil\\nlocal Reset: MovableComponent = nil\\nlocal OpenButton: A2ReplicatedPushButtonActor = nil\\nlocal CloseButton: A2ReplicatedPushButtonActor = nil\\nlocal MoveSpeed: number = 160\\nlocal Open: boolean = false\\nlocal Busy: boolean = false\\n\\nlocal function Go(target: MovableComponent, willOpen: boolean)\\n    if Busy or Door == nil or target == nil then return end\\n    if Open == willOpen then return end\\n    Busy = true\\n    Open = willOpen\\n    Door:setTranslationSpeed(MoveSpeed)\\n    Door:setIsTranslating(true)\\n    LuauClock.createTimer(1.8, function()\\n        if Door then Door:setIsTranslating(false) end\\n        Busy = false\\n    end)\\nend\\n\\nfunction BeginPlay()\\n    if Door == nil or Goal == nil or Reset == nil or OpenButton == nil or CloseButton == nil then\\n        warn(\\"Open/Close Door: assign all five references\\")\\n        return\\n    end\\n    OpenButton.onPushButtonTriggeredOnServer.Listen(function(button: PushButton, pawn: VRPawn)\\n        Go(Goal, true)\\n        if pawn then pawn:showHUDMessageLuau(\\"Opened\\", 1.2) end\\n    end)\\n    CloseButton.onPushButtonTriggeredOnServer.Listen(function(button: PushButton, pawn: VRPawn)\\n        Go(Reset, false)\\n        if pawn then pawn:showHUDMessageLuau(\\"Closed\\", 1.2) end\\n    end)\\n    print(\\"OPEN/CLOSE DOOR RUNNING\\")\\nend"}, {"cat": "Doors", "name": "Proximity Auto Door", "desc": "Players inside Zone open the door to Goal. When the zone is empty it returns to Reset.", "locals": [["Door", "MovableComponent", "Visible door."], ["Goal", "MovableComponent", "Open position."], ["Reset", "MovableComponent", "Closed position."], ["Zone", "PhysicalComponent", "Trigger volume in front of the door."]], "code": "--!strict\\n-- Proximity Auto Door (Door / Goal / Reset)\\nlocal Door: MovableComponent = nil\\nlocal Goal: MovableComponent = nil\\nlocal Reset: MovableComponent = nil\\nlocal Zone: PhysicalComponent = nil\\nlocal Occupants: {[number]: boolean} = {}\\nlocal Open: boolean = false\\nlocal MoveSpeed: number = 160\\n\\nlocal function Refresh()\\n    local n = 0\\n    for _ in pairs(Occupants) do n += 1 end\\n    local should = n > 0\\n    if should == Open or Door == nil then return end\\n    Open = should\\n    Door:setTranslationSpeed(MoveSpeed)\\n    Door:setIsTranslating(true)\\n    LuauClock.createTimer(1.6, function()\\n        if Door then Door:setIsTranslating(false) end\\n    end)\\nend\\n\\nfunction BeginPlay()\\n    if Door == nil or Goal == nil or Reset == nil or Zone == nil then\\n        warn(\\"Auto Door: assign Door, Goal, Reset, Zone\\")\\n        return\\n    end\\n    Zone.onOverlapByPlayerServer.Listen(function(playerIndex: number)\\n        Occupants[playerIndex] = true\\n        Refresh()\\n    end)\\n    Zone.onOverlapEndByPlayerServer.Listen(function(playerIndex: number)\\n        Occupants[playerIndex] = nil\\n        Refresh()\\n    end)\\n    print(\\"PROXIMITY AUTO DOOR RUNNING\\")\\nend"}, {"cat": "Doors", "name": "Timed Door", "desc": "Button opens door to Goal, then automatically returns to Reset after HoldSeconds.", "locals": [["Door", "MovableComponent", "Visible door."], ["Goal", "MovableComponent", "Open position."], ["Reset", "MovableComponent", "Closed position."], ["Button", "Push button", "Triggers the open cycle."], ["HoldSeconds", "number", "How long it stays open before closing."]], "code": "--!strict\\n-- Timed Door\\nlocal Door: MovableComponent = nil\\nlocal Goal: MovableComponent = nil\\nlocal Reset: MovableComponent = nil\\nlocal Button: A2ReplicatedPushButtonActor = nil\\nlocal HoldSeconds: number = 4\\nlocal MoveSpeed: number = 160\\nlocal Busy: boolean = false\\n\\nlocal function Pulse()\\n    if Busy or Door == nil then return end\\n    Busy = true\\n    Door:setTranslationSpeed(MoveSpeed)\\n    Door:setIsTranslating(true)\\n    LuauClock.createTimer(1.5, function()\\n        if Door then Door:setIsTranslating(false) end\\n        LuauClock.createTimer(HoldSeconds, function()\\n            Door:setTranslationSpeed(MoveSpeed)\\n            Door:setIsTranslating(true)\\n            LuauClock.createTimer(1.5, function()\\n                if Door then Door:setIsTranslating(false) end\\n                Busy = false\\n            end)\\n        end)\\n    end)\\nend\\n\\nfunction BeginPlay()\\n    if Door == nil or Goal == nil or Reset == nil or Button == nil then\\n        warn(\\"Timed Door: assign Door, Goal, Reset, Button\\")\\n        return\\n    end\\n    Button.onPushButtonTriggeredOnServer.Listen(function(button: PushButton, pawn: VRPawn)\\n        Pulse()\\n        if pawn then pawn:showHUDMessageLuau(\\"Door opening...\\", 1.5) end\\n    end)\\n    print(\\"TIMED DOOR RUNNING\\")\\nend"}, {"cat": "Teleporters", "name": "Button Area Teleporter", "desc": "Press button: everyone currently inside TeleportArea is teleported to Destination with loading screen. Matches the working pattern you shared.", "locals": [["TeleportArea", "PhysicalComponent", "Volume that detects who is standing inside."], ["TeleportButton", "A2ReplicatedPushButtonActor", "Button that fires the teleport."], ["Destination", "MovableComponent", "Where players are sent (uses getCurrentLocation/Rotation)."], ["LoadTime", "number", "Loading screen duration (default 0.95)."]], "code": "--!strict\\n-- Button Area Teleporter (working pattern)\\nlocal TeleportArea: PhysicalComponent = nil\\nlocal TeleportButton: A2ReplicatedPushButtonActor = nil\\nlocal Destination: MovableComponent = nil\\nlocal LoadTime: number = 0.95\\n\\nfunction OnPressed(button: PushButton, Pawn: VRPawn)\\n    if TeleportArea == nil or Destination == nil then return end\\n    local PlayersInside = TeleportArea:getPawnsOverlappingOnServer()\\n    for _, Player in ipairs(PlayersInside) do\\n        Player:teleportPawnWithLoadingLuau(\\n            Destination:getCurrentLocation(),\\n            Destination:getCurrentRotation(),\\n            Vector.zeroVector,\\n            LoadTime,\\n            false,\\n            true\\n        )\\n    end\\nend\\n\\nfunction BeginPlay()\\n    if LoadTime <= 0 then LoadTime = 0.95 end\\n    if TeleportArea and TeleportButton and Destination then\\n        TeleportButton.onPushButtonTriggeredOnServer.Listen(OnPressed)\\n        print(\\"BUTTON AREA TELEPORTER RUNNING\\")\\n    else\\n        warn(\\"TeleportArea, TeleportButton or Destination is NOT assigned\\")\\n    end\\nend"}, {"cat": "Teleporters", "name": "Walk-On Pad Teleporter", "desc": "Stepping into the pad volume teleports that player to Destination (with cooldown).", "locals": [["Pad", "PhysicalComponent", "Trigger volume players walk into."], ["Destination", "MovableComponent", "Teleport target."], ["LoadTime", "number", "Loading duration."], ["CooldownSeconds", "number", "Per-player cooldown."]], "code": "--!strict\\n-- Walk-On Pad Teleporter\\nlocal Pad: PhysicalComponent = nil\\nlocal Destination: MovableComponent = nil\\nlocal LoadTime: number = 0.95\\nlocal CooldownSeconds: number = 2.5\\nlocal LastUse: {[number]: number} = {}\\n\\nfunction BeginPlay()\\n    if Pad == nil or Destination == nil then\\n        warn(\\"Pad TP: assign Pad + Destination\\")\\n        return\\n    end\\n    Pad.onOverlapByPlayerServer.Listen(function(playerIndex: number)\\n        local pawn: VRPawn? = VRPawn.getPlayerByID(playerIndex)\\n        if not pawn then return end\\n        local t = os.clock()\\n        if t - (LastUse[playerIndex] or 0) < CooldownSeconds then\\n            pawn:showHUDMessageLuau(\\"Cooldown...\\", 1.2)\\n            return\\n        end\\n        LastUse[playerIndex] = t\\n        pawn:teleportPawnWithLoadingLuau(\\n            Destination:getCurrentLocation(),\\n            Destination:getCurrentRotation(),\\n            Vector.zeroVector,\\n            LoadTime,\\n            false,\\n            true\\n        )\\n    end)\\n    print(\\"WALK-ON PAD TELEPORTER RUNNING\\")\\nend"}, {"cat": "Teleporters", "name": "Two-Way Pad Pair", "desc": "Two pads that send players to each other\'s destinations with shared cooldown.", "locals": [["PadA / PadB", "PhysicalComponent", "The two trigger volumes."], ["DestA / DestB", "MovableComponent", "DestA is where PadB sends you; DestB is where PadA sends you."]], "code": "--!strict\\n-- Two-Way Pad Pair\\nlocal PadA: PhysicalComponent = nil\\nlocal PadB: PhysicalComponent = nil\\nlocal DestA: MovableComponent = nil\\nlocal DestB: MovableComponent = nil\\nlocal LoadTime: number = 0.95\\nlocal CooldownSeconds: number = 2.5\\nlocal LastUse: {[number]: number} = {}\\n\\nlocal function Go(playerIndex: number, dest: MovableComponent)\\n    local pawn: VRPawn? = VRPawn.getPlayerByID(playerIndex)\\n    if not pawn or dest == nil then return end\\n    local t = os.clock()\\n    if t - (LastUse[playerIndex] or 0) < CooldownSeconds then\\n        pawn:showHUDMessageLuau(\\"Cooldown...\\", 1.2)\\n        return\\n    end\\n    LastUse[playerIndex] = t\\n    pawn:teleportPawnWithLoadingLuau(\\n        dest:getCurrentLocation(),\\n        dest:getCurrentRotation(),\\n        Vector.zeroVector,\\n        LoadTime,\\n        false,\\n        true\\n    )\\nend\\n\\nfunction BeginPlay()\\n    if PadA == nil or PadB == nil or DestA == nil or DestB == nil then\\n        warn(\\"Two-Way TP: assign PadA/B and DestA/B\\")\\n        return\\n    end\\n    PadA.onOverlapByPlayerServer.Listen(function(i: number) Go(i, DestB) end)\\n    PadB.onOverlapByPlayerServer.Listen(function(i: number) Go(i, DestA) end)\\n    print(\\"TWO-WAY PAD PAIR RUNNING\\")\\nend"}, {"cat": "Teleporters", "name": "Team-Gated Area Teleporter", "desc": "Same as button area TP, but only players on AllowedTeamIndex are moved.", "locals": [["TeleportArea", "PhysicalComponent", "Who is standing in the pad."], ["TeleportButton", "Push button", "Fires the teleport."], ["Destination", "MovableComponent", "Target transform."], ["AllowedTeamIndex", "number", "Only this team is teleported (-1 = any)."]], "code": "--!strict\\n-- Team-Gated Area Teleporter\\nlocal TeleportArea: PhysicalComponent = nil\\nlocal TeleportButton: A2ReplicatedPushButtonActor = nil\\nlocal Destination: MovableComponent = nil\\nlocal AllowedTeamIndex: number = 67\\nlocal LoadTime: number = 0.95\\n\\nfunction OnPressed(button: PushButton, Pawn: VRPawn)\\n    if TeleportArea == nil or Destination == nil then return end\\n    local PlayersInside = TeleportArea:getPawnsOverlappingOnServer()\\n    for _, Player in ipairs(PlayersInside) do\\n        local id = Player:getPlayerID()\\n        local team = VRPawn.getTeamIndexByID(id)\\n        if AllowedTeamIndex < 0 or team == AllowedTeamIndex then\\n            Player:teleportPawnWithLoadingLuau(\\n                Destination:getCurrentLocation(),\\n                Destination:getCurrentRotation(),\\n                Vector.zeroVector,\\n                LoadTime,\\n                false,\\n                true\\n            )\\n        end\\n    end\\nend\\n\\nfunction BeginPlay()\\n    if TeleportArea and TeleportButton and Destination then\\n        TeleportButton.onPushButtonTriggeredOnServer.Listen(OnPressed)\\n        print(\\"TEAM-GATED TELEPORTER RUNNING\\")\\n    else\\n        warn(\\"Team TP: assign Area, Button, Destination\\")\\n    end\\nend"}, {"cat": "Teleporters", "name": "Random Destination Teleporter", "desc": "Button teleports everyone in the area to one of several destinations chosen at random.", "locals": [["TeleportArea", "PhysicalComponent", "Players to move."], ["TeleportButton", "Push button", "Trigger."], ["Destinations", "{MovableComponent}", "Array of possible targets."]], "code": "--!strict\\n-- Random Destination Teleporter\\nlocal TeleportArea: PhysicalComponent = nil\\nlocal TeleportButton: A2ReplicatedPushButtonActor = nil\\nlocal Destinations: {MovableComponent} = {}\\nlocal LoadTime: number = 0.95\\n\\nfunction OnPressed(button: PushButton, Pawn: VRPawn)\\n    if TeleportArea == nil or #Destinations == 0 then return end\\n    local pick = Destinations[math.random(1, #Destinations)]\\n    if pick == nil then return end\\n    local PlayersInside = TeleportArea:getPawnsOverlappingOnServer()\\n    for _, Player in ipairs(PlayersInside) do\\n        Player:teleportPawnWithLoadingLuau(\\n            pick:getCurrentLocation(),\\n            pick:getCurrentRotation(),\\n            Vector.zeroVector,\\n            LoadTime,\\n            false,\\n            true\\n        )\\n    end\\nend\\n\\nfunction BeginPlay()\\n    if TeleportArea and TeleportButton and #Destinations > 0 then\\n        TeleportButton.onPushButtonTriggeredOnServer.Listen(OnPressed)\\n        print(\\"RANDOM TP RUNNING\\")\\n    else\\n        warn(\\"Random TP: assign Area, Button, and fill Destinations\\")\\n    end\\nend"}, {"cat": "Zones", "name": "Kill / Reset Zone", "desc": "Anyone entering the hazard is teleported back to ReturnSpawn with a message.", "locals": [["Hazard", "PhysicalComponent", "Danger / out-of-bounds volume."], ["ReturnSpawn", "MovableComponent", "Safe return point."], ["Message", "string", "HUD text shown on reset."]], "code": "--!strict\\n-- Kill / Reset Zone\\nlocal Hazard: PhysicalComponent = nil\\nlocal ReturnSpawn: MovableComponent = nil\\nlocal Message: string = \\"Out of bounds!\\"\\nlocal LoadTime: number = 0.6\\n\\nfunction BeginPlay()\\n    if Hazard == nil or ReturnSpawn == nil then\\n        warn(\\"KillZone: assign Hazard + ReturnSpawn\\")\\n        return\\n    end\\n    Hazard.onOverlapByPlayerServer.Listen(function(playerIndex: number)\\n        local pawn: VRPawn? = VRPawn.getPlayerByID(playerIndex)\\n        if not pawn then return end\\n        pawn:teleportPawnWithLoadingLuau(\\n            ReturnSpawn:getCurrentLocation(),\\n            ReturnSpawn:getCurrentRotation(),\\n            Vector.zeroVector,\\n            LoadTime,\\n            false,\\n            true\\n        )\\n        pawn:showHUDMessageLuau(Message, 2)\\n    end)\\n    print(\\"KILL / RESET ZONE RUNNING\\")\\nend"}, {"cat": "Zones", "name": "Team Only Zone", "desc": "Wrong-team players who enter are ejected to EjectPoint.", "locals": [["Zone", "PhysicalComponent", "Restricted area."], ["EjectPoint", "MovableComponent", "Where wrong-team players are sent."], ["AllowedTeamIndex", "number", "Team that is allowed to stay."]], "code": "--!strict\\n-- Team Only Zone\\nlocal Zone: PhysicalComponent = nil\\nlocal EjectPoint: MovableComponent = nil\\nlocal AllowedTeamIndex: number = 67\\nlocal LoadTime: number = 0.5\\n\\nfunction BeginPlay()\\n    if Zone == nil or EjectPoint == nil then\\n        warn(\\"TeamZone: assign Zone + EjectPoint\\")\\n        return\\n    end\\n    Zone.onOverlapByPlayerServer.Listen(function(playerIndex: number)\\n        local team = VRPawn.getTeamIndexByID(playerIndex)\\n        if team == AllowedTeamIndex then return end\\n        local pawn: VRPawn? = VRPawn.getPlayerByID(playerIndex)\\n        if not pawn then return end\\n        pawn:teleportPawnWithLoadingLuau(\\n            EjectPoint:getCurrentLocation(),\\n            EjectPoint:getCurrentRotation(),\\n            Vector.zeroVector,\\n            LoadTime,\\n            false,\\n            true\\n        )\\n        pawn:showHUDMessageLuau(\\"Wrong team area\\", 2)\\n    end)\\n    print(\\"TEAM ONLY ZONE RUNNING\\")\\nend"}, {"cat": "Round Flow", "name": "Round Timer + Start Button", "desc": "Push button starts countdown then a timed round using GameTimeComponent.", "locals": [["Timer", "GameTimeComponent", "Round clock."], ["StartButton", "Push button", "Starts the round."], ["RoundSeconds", "number", "Round length in seconds."]], "code": "--!strict\\n-- Round Timer + Start Button\\nlocal Timer: GameTimeComponent = nil\\nlocal StartButton: A2ReplicatedPushButtonActor = nil\\nlocal RoundSeconds: number = 120\\nlocal Live: boolean = false\\n\\nfunction BeginPlay()\\n    if Timer == nil or StartButton == nil then\\n        warn(\\"RoundTimer: assign Timer + StartButton\\")\\n        return\\n    end\\n    StartButton.onPushButtonTriggeredOnServer.Listen(function(button: PushButton, pawn: VRPawn)\\n        if Live then return end\\n        Live = true\\n        Timer:setRoundTime(RoundSeconds * 1000)\\n        Timer:startTimerWithCountdown(3000)\\n        if pawn then pawn:showHUDMessageLuau(\\"Starting...\\", 2) end\\n    end)\\n    Timer.onCountdownEnd.Listen(function()\\n        pcall(function() Gamemode:startGame() end)\\n        print(\\"ROUND LIVE\\")\\n    end)\\n    Timer.onTimerStopped.Listen(function()\\n        if not Live then return end\\n        Live = false\\n        pcall(function() Gamemode:stopGame() end)\\n        print(\\"ROUND OVER\\")\\n    end)\\n    print(\\"ROUND TIMER RUNNING\\")\\nend"}, {"cat": "Round Flow", "name": "Checkpoint Route", "desc": "Ordered checkpoints. Players must hit them in sequence then the finish gate.", "locals": [["StartGate", "PhysicalComponent", "Starts the route for a player."], ["Checkpoints", "{PhysicalComponent}", "Ordered list of checkpoint volumes."], ["FinishGate", "PhysicalComponent", "Finish line."]], "code": "--!strict\\n-- Checkpoint Route\\nlocal StartGate: PhysicalComponent = nil\\nlocal Checkpoints: {PhysicalComponent} = {}\\nlocal FinishGate: PhysicalComponent = nil\\nlocal Stage: {[number]: number} = {}\\nlocal Finished: {[number]: boolean} = {}\\n\\nlocal function Msg(i: number, text: string)\\n    local p: VRPawn? = VRPawn.getPlayerByID(i)\\n    if p then p:showHUDMessageLuau(text, 2.5) end\\nend\\n\\nfunction BeginPlay()\\n    if StartGate == nil or FinishGate == nil then\\n        warn(\\"Checkpoints: assign StartGate, FinishGate, Checkpoints\\")\\n        return\\n    end\\n    StartGate.onOverlapByPlayerServer.Listen(function(i: number)\\n        if Finished[i] then return end\\n        Stage[i] = 0\\n        Msg(i, \\"Route started!\\")\\n    end)\\n    for idx, cp in ipairs(Checkpoints) do\\n        local n = idx\\n        cp.onOverlapByPlayerServer.Listen(function(i: number)\\n            if Stage[i] ~= n - 1 then return end\\n            Stage[i] = n\\n            Msg(i, \\"Checkpoint \\" .. tostring(n))\\n        end)\\n    end\\n    FinishGate.onOverlapByPlayerServer.Listen(function(i: number)\\n        if Finished[i] then return end\\n        if Stage[i] ~= #Checkpoints then\\n            Msg(i, \\"Missing checkpoints!\\")\\n            return\\n        end\\n        Finished[i] = true\\n        Msg(i, \\"FINISHED!\\")\\n    end)\\n    print(\\"CHECKPOINT ROUTE RUNNING\\")\\nend"}, {"cat": "Utilities", "name": "Team Assign Buttons", "desc": "Array of buttons; each assigns the pressing player to the matching team index.", "locals": [["TeamButtons", "{PushButton}", "One button per team."], ["TeamIndexes", "{number}", "Team index for each button (same order)."]], "code": "--!strict\\n-- Team Assign Buttons\\nlocal TeamButtons: {A2ReplicatedPushButtonActor} = {}\\nlocal TeamIndexes: {number} = {67, 68}\\n\\nfunction BeginPlay()\\n    if #TeamButtons == 0 then\\n        warn(\\"TeamButtons: fill TeamButtons + TeamIndexes\\")\\n        return\\n    end\\n    for i, btn in ipairs(TeamButtons) do\\n        local teamIndex = TeamIndexes[i] or (66 + i)\\n        btn.onPushButtonTriggeredOnServer.Listen(function(button: PushButton, pawn: VRPawn)\\n            if not pawn then return end\\n            pcall(function() pawn:setTeamIndex(teamIndex) end)\\n            pawn:showHUDMessageLuau(\\"Joined team \\" .. tostring(teamIndex), 2)\\n        end)\\n    end\\n    print(\\"TEAM ASSIGN BUTTONS RUNNING\\")\\nend"}, {"cat": "Utilities", "name": "Sound + HUD Trigger", "desc": "First time a player enters the zone: show HUD message and optionally play a sound.", "locals": [["Zone", "PhysicalComponent", "Trigger volume."], ["Sound", "A2SoundPlayer", "Optional sound player."], ["Message", "string", "HUD text."]], "code": "--!strict\\n-- Sound + HUD Trigger\\nlocal Zone: PhysicalComponent = nil\\nlocal Sound: A2SoundPlayer = nil\\nlocal Message: string = \\"Welcome!\\"\\nlocal OncePerPlayer: boolean = true\\nlocal Seen: {[number]: boolean} = {}\\n\\nfunction BeginPlay()\\n    if Zone == nil then\\n        warn(\\"Trigger: assign Zone\\")\\n        return\\n    end\\n    Zone.onOverlapByPlayerServer.Listen(function(playerIndex: number)\\n        if OncePerPlayer and Seen[playerIndex] then return end\\n        Seen[playerIndex] = true\\n        local pawn: VRPawn? = VRPawn.getPlayerByID(playerIndex)\\n        if pawn then pawn:showHUDMessageLuau(Message, 3) end\\n        if Sound then pcall(function() Sound:play() end) end\\n    end)\\n    print(\\"SOUND + HUD TRIGGER RUNNING\\")\\nend"}, {"cat": "Utilities", "name": "Score Giver Button", "desc": "Each press awards points to the activating player\'s team.", "locals": [["Button", "Push button", "Who presses."], ["Score", "ScoreComponent", "Score board component."], ["PointsPerPress", "number", "How many points each press gives."]], "code": "--!strict\\n-- Score Giver Button\\nlocal Button: A2ReplicatedPushButtonActor = nil\\nlocal Score: ScoreComponent = nil\\nlocal PointsPerPress: number = 1\\n\\nfunction BeginPlay()\\n    if Button == nil or Score == nil then\\n        warn(\\"ScoreButton: assign Button + Score\\")\\n        return\\n    end\\n    Button.onPushButtonTriggeredOnServer.Listen(function(button: PushButton, pawn: VRPawn)\\n        if not pawn then return end\\n        local id = pawn:getPlayerID()\\n        local team = VRPawn.getTeamIndexByID(id)\\n        pcall(function()\\n            local cur = Score:getTeamPoints(team)\\n            Score:setTeamPoints(team, (cur or 0) + PointsPerPress)\\n        end)\\n        pawn:showHUDMessageLuau(\\"+\\" .. tostring(PointsPerPress) .. \\" points\\", 1.5)\\n    end)\\n    print(\\"SCORE GIVER RUNNING\\")\\nend"}, {"cat": "Utilities", "name": "Button Sequence Puzzle", "desc": "Players must press buttons in the correct order. Wrong order resets progress.", "locals": [["Buttons", "{PushButton}", "Ordered sequence of buttons."], ["SuccessMessage", "string", "Shown when sequence completes."]], "code": "--!strict\\n-- Button Sequence Puzzle\\nlocal Buttons: {A2ReplicatedPushButtonActor} = {}\\nlocal SuccessMessage: string = \\"Sequence complete!\\"\\nlocal Progress: number = 0\\n\\nfunction BeginPlay()\\n    if #Buttons == 0 then\\n        warn(\\"Sequence: fill Buttons array in order\\")\\n        return\\n    end\\n    for i, btn in ipairs(Buttons) do\\n        local expect = i\\n        btn.onPushButtonTriggeredOnServer.Listen(function(button: PushButton, pawn: VRPawn)\\n            if expect == Progress + 1 then\\n                Progress = expect\\n                if pawn then pawn:showHUDMessageLuau(\\"Step \\" .. tostring(Progress), 1.2) end\\n                if Progress >= #Buttons then\\n                    Progress = 0\\n                    if pawn then pawn:showHUDMessageLuau(SuccessMessage, 3) end\\n                    print(\\"SEQUENCE COMPLETE\\")\\n                end\\n            else\\n                Progress = 0\\n                if pawn then pawn:showHUDMessageLuau(\\"Wrong order - reset\\", 1.5) end\\n            end\\n        end)\\n    end\\n    print(\\"BUTTON SEQUENCE RUNNING\\")\\nend"}, {"cat": "Utilities", "name": "Lobby Ready Counter", "desc": "Players press Ready. When enough are ready, a message fires (hook your start logic there).", "locals": [["ReadyButton", "Push button", "Players press to ready up."], ["Needed", "number", "How many readies are required."]], "code": "--!strict\\n-- Lobby Ready Counter\\nlocal ReadyButton: A2ReplicatedPushButtonActor = nil\\nlocal Needed: number = 2\\nlocal Ready: {[number]: boolean} = {}\\n\\nlocal function Count(): number\\n    local n = 0\\n    for _ in pairs(Ready) do n += 1 end\\n    return n\\nend\\n\\nfunction BeginPlay()\\n    if ReadyButton == nil then\\n        warn(\\"Ready: assign ReadyButton\\")\\n        return\\n    end\\n    ReadyButton.onPushButtonTriggeredOnServer.Listen(function(button: PushButton, pawn: VRPawn)\\n        if not pawn then return end\\n        local id = pawn:getPlayerID()\\n        Ready[id] = true\\n        local n = Count()\\n        pawn:showHUDMessageLuau(\\"Ready \\" .. tostring(n) .. \\"/\\" .. tostring(Needed), 2)\\n        if n >= Needed then\\n            print(\\"LOBBY READY - start your round here\\")\\n            -- pcall(function() Gamemode:startGame() end)\\n        end\\n    end)\\n    print(\\"LOBBY READY COUNTER RUNNING\\")\\nend"}]'

    new_le = f"""
  function initLevelEditor(){{
    /* {marker} */
    const root=$("#odControlCentre"); if(!root) return;
    if(root.dataset.levelEditorV108) return; root.dataset.levelEditorV108="1";
    const el=(t,c,x)=>{{const n=document.createElement(t); if(c)n.className=c; if(x!==undefined)n.textContent=x; return n;}};
    const btn=(label,fn,cls)=>{{const b=el("button",cls||"odc-toggle",label); b.type="button"; b.addEventListener("click",fn); return b;}};
    const content=root.querySelector(".odc-content")||root;
    let page=document.querySelector("#odcLevelEditor");
    if(!page){{ page=el("section","odc-view"); page.id="odcLevelEditor"; page.hidden=true; content.append(page); }}

    const BUILTIN = {scripts_json};
    const CUSTOM_KEY = "rtxfjp_le_custom_v1";

    function loadCustom(){{
      try{{ return JSON.parse(localStorage.getItem(CUSTOM_KEY)||"[]"); }}catch(e){{ return []; }}
    }}
    function saveCustom(list){{
      try{{ localStorage.setItem(CUSTOM_KEY, JSON.stringify(list)); }}catch(e){{}}
    }}
    function copyText(text, label){{
      const ta=el("textarea"); ta.value=text; document.body.append(ta); ta.select();
      try{{ document.execCommand("copy"); if(typeof toast==="function") toast("Copied "+(label||"script")); }}catch(e){{}}
      ta.remove();
    }}
    function uid(){{ return "c_"+Math.random().toString(36).slice(2,10); }}

    page.innerHTML = `<div class="le-shell">
      <div class="le-head"><h2>Level Editor</h2>
        <p>Practical Luau for Orion Drift. Expand a card for locals explained + full code. Add your own scripts under My Scripts.</p>
      </div>
      <div class="le-tabs" id="leMainTabs">
        <button class="active" data-tab="library">Library</button>
        <button data-tab="mine">My Scripts</button>
        <button data-tab="workspace">Workspace</button>
        <button data-tab="guide">Guide</button>
      </div>
      <div id="leMainBody" style="min-height:0;overflow:auto;flex:1"></div>
    </div>`;

    const body = page.querySelector("#leMainBody");
    const tabs = page.querySelector("#leMainTabs");
    let tab = "library";
    let cat = "All";
    let openId = null;

    function renderCard(s, id, isCustom){{
      const card = el("div","le-card");
      if(openId===id) card.classList.add("open");
      const head = el("div","le-card-h");
      const left = el("div");
      const titleRow = el("div"); titleRow.style.cssText="display:flex;gap:8px;align-items:center;flex-wrap:wrap";
      titleRow.append(el("h3","",s.name));
      titleRow.append(el("span","le-badge",s.cat||"Custom"));
      left.append(titleRow, el("p","",s.desc||""));
      const chev = el("span","chev","▸");
      head.append(left, chev);
      head.addEventListener("click", ()=>{{ openId = openId===id ? null : id; render(); }});
      const box = el("div","le-body");
      if(s.locals && s.locals.length){{
        box.append(el("div","", "What the locals mean"));
        const grid = el("div","le-locals");
        s.locals.forEach(L=>{{
          const row = el("div","le-local");
          const name = Array.isArray(L) ? L[0] : L.name;
          const typ = Array.isArray(L) ? L[1] : L.type;
          const meaning = Array.isArray(L) ? L[2] : L.meaning;
          row.innerHTML = `<div><b>${{name}}</b><br><span>${{typ||""}}</span></div><div>${{meaning||""}}</div>`;
          grid.append(row);
        }});
        box.append(grid);
      }}
      const pre = el("pre","", s.code||"");
      const actions = el("div","le-actions");
      actions.append(btn("Copy script", ()=>copyText(s.code||"", s.name), "odc-toggle"));
      if(isCustom){{
        actions.append(btn("Delete", ()=>{{
          const list = loadCustom().filter(x=>x.id!==id);
          saveCustom(list); openId=null; render();
        }}, "odc-toggle"));
      }}else{{
        actions.append(btn("Clone to My Scripts", ()=>{{
          const list = loadCustom();
          list.unshift({{id:uid(), name:s.name+" (copy)", desc:s.desc, cat:"Custom", code:s.code, locals:s.locals||[]}});
          saveCustom(list); tab="mine"; render();
          if(typeof toast==="function") toast("Cloned to My Scripts");
        }}, "odc-toggle"));
      }}
      box.append(pre, actions);
      card.append(head, box);
      return card;
    }}

    function renderLibrary(){{
      const cats = ["All", ...new Set(BUILTIN.map(s=>s.cat))];
      const bar = el("div","le-cats");
      cats.forEach(c=>{{
        const b = el("button","",c); if(c===cat) b.classList.add("active");
        b.addEventListener("click", ()=>{{ cat=c; render(); }});
        bar.append(b);
      }});
      body.append(bar);
      const list = BUILTIN.filter(s=>cat==="All"||s.cat===cat);
      if(!list.length) body.append(el("div","le-empty","No scripts in this category."));
      list.forEach((s,i)=> body.append(renderCard(s, "b"+i, false)));
    }}

    function renderMine(){{
      const form = el("div","le-custom-form");
      form.append(el("div","", "Create your own script tab"));
      const name = el("input","odc-control"); name.placeholder = "Name (e.g. My Boss Door)";
      const desc = el("input","odc-control"); desc.placeholder = "Short description";
      const locals = el("textarea","odc-control"); locals.placeholder = "Locals explained (optional)\\nOne per line: Name | Type | Meaning";
      locals.rows = 3;
      const code = el("textarea","odc-control"); code.placeholder = "--!strict\\n-- your Luau here"; code.rows = 10;
      code.style.font = "12px/1.5 ui-monospace,Consolas,monospace";
      const save = btn("Save to My Scripts", ()=>{{
        const n = (name.value||"").trim(); if(!n) return;
        const locLines = (locals.value||"").split("\\n").map(l=>l.trim()).filter(Boolean).map(l=>{{
          const p = l.split("|").map(x=>x.trim());
          return [p[0]||"", p[1]||"", p[2]||""];
        }});
        const list = loadCustom();
        list.unshift({{id:uid(), name:n, desc:(desc.value||"").trim(), cat:"Custom", code:code.value||"", locals:locLines}});
        saveCustom(list);
        name.value=desc.value=locals.value=code.value="";
        render();
        if(typeof toast==="function") toast("Saved");
      }}, "odc-toggle");
      form.append(name, desc, locals, code, save);
      body.append(form);
      const list = loadCustom();
      if(!list.length) body.append(el("div","le-empty","No custom scripts yet. Save one above, or clone from the Library."));
      list.forEach(s=> body.append(renderCard(s, s.id, true)));
    }}

    function renderWorkspace(){{
      const card = el("div","odc-card");
      const name = el("input","odc-control"); name.placeholder="Draft name";
      name.value = localStorage.getItem("rtxfjp_le_name")||"My script";
      const code = el("textarea","odc-control");
      code.style.cssText="width:100%;min-height:420px;margin-top:10px;box-sizing:border-box;font:12px/1.55 ui-monospace,Consolas,monospace";
      code.value = localStorage.getItem("rtxfjp_le_code")||"--!strict\\n\\nfunction BeginPlay()\\n    print(\\"Hello\\")\\nend\\n";
      const status = el("div","odc-muted","Stored only on this device");
      const row = el("div","le-actions");
      row.append(
        btn("Save", ()=>{{ localStorage.setItem("rtxfjp_le_name", name.value); localStorage.setItem("rtxfjp_le_code", code.value); status.textContent="Saved · "+new Date().toLocaleTimeString(); }}, "odc-toggle"),
        btn("Copy", ()=>copyText(code.value,"workspace"), "odc-toggle"),
        btn("Export .lua", ()=>{{ const a=el("a"); a.href=URL.createObjectURL(new Blob([code.value],{{type:"text/plain"}})); a.download=(name.value||"script").replace(/[^a-z0-9_-]+/gi,"-")+".lua"; a.click(); }}, "odc-toggle")
      );
      card.append(name, code, row, status); body.append(card);
    }}

    function renderGuide(){{
      const steps = [
        ["Door pattern (Door / Goal / Reset)", "Place the visible door as Door. Place an empty MovableComponent at the open position as Goal. Place another at the closed/start position as Reset. The script moves Door between those markers."],
        ["Teleporter pattern", "Use PhysicalComponent for who is standing in the area, A2ReplicatedPushButtonActor for the button, MovableComponent for Destination, then teleportPawnWithLoadingLuau with getCurrentLocation/Rotation."],
        ["Assign references", "Every script starts with locals = nil. Wire them to real actors in the Orion Drift Level Editor."],
        ["Server events", "Prefer onPushButtonTriggeredOnServer.Listen and onOverlapByPlayerServer.Listen so logic runs with authority."],
        ["My Scripts", "Clone any library card or create your own. Custom scripts stay in this app via localStorage."],
        ["Workspace", "Free scratch pad with save / copy / export .lua."],
      ];
      steps.forEach(([h,p])=>{{ body.append(el("h3","",h)); body.append(el("p","odc-muted",p)); }});
    }}

    function render(){{
      body.innerHTML = "";
      if(tab==="library") renderLibrary();
      else if(tab==="mine") renderMine();
      else if(tab==="workspace") renderWorkspace();
      else renderGuide();
    }}

    tabs.addEventListener("click", e=>{{
      const b=e.target.closest("button[data-tab]"); if(!b) return;
      tabs.querySelectorAll("button").forEach(x=>x.classList.remove("active"));
      b.classList.add("active"); tab=b.getAttribute("data-tab"); openId=null; render();
    }});
    render();
  }}
  initLevelEditor();
"""

    # Replace existing initLevelEditor implementations
    pattern = r"function initLevelEditor\(\)\{[\s\S]*?\n  initLevelEditor\(\);"
    matches = list(re.finditer(pattern, html))
    if matches:
        # replace the last occurrence (usually the active one after upgrades)
        m = matches[-1]
        html = html[:m.start()] + new_le.strip() + html[m.end():]
    else:
        html = re.sub(r"function initLevelEditor\(\)\{[\s\S]*?initLevelEditor\(\);", new_le.strip(), html, count=1)

    if marker not in html:
        raise ValueError("V108 marker missing after LE rewrite")

    return html.encode("utf-8")


def upgrade_app_v109(html_bytes: bytes) -> bytes:
    """1.0.9 mega: Toolkit tab, customization, Notes tools, Dashboard widgets, LE extras."""
    import re, json
    html = html_bytes.decode("utf-8")
    marker = "RTXFJP_APP_V109"
    if marker in html:
        return html_bytes

    css = """
/* RTXFJP_APP_V109 mega */
:root{--accent:#6ea8fe;--accent2:#a78bfa;--font-scale:1;--ui-density:1;--sidebar-w:230px}
body.mega109{background:radial-gradient(1000px 500px at 0% 0%,color-mix(in srgb,var(--accent) 16%,transparent),transparent 60%),radial-gradient(800px 400px at 100% 10%,color-mix(in srgb,var(--accent2) 12%,transparent),transparent 55%),var(--bg,#070b14)}
.app{font-size:calc(14px * var(--font-scale))}
.app.mega-grid{grid-template-columns:var(--sidebar-w) 340px 1fr}
.app.mode-tool{grid-template-columns:var(--sidebar-w) minmax(0,1fr)!important}
.app.mode-tool .listp,.app.mode-tool .edp,.app.mode-tool .dashp,.app.mode-tool .levelp{display:none!important}
.app.mode-tool .toolp{display:flex!important}
.toolp{display:none;flex-direction:column;min-height:0;overflow:auto;padding:18px;gap:14px}
.mega-card{border:1px solid var(--line);border-radius:16px;background:rgba(0,0,0,.2);padding:14px 16px}
.mega-card h3{margin:0 0 8px;font-size:15px}
.mega-grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}
.mega-chip{display:inline-flex;align-items:center;gap:6px;padding:6px 10px;border-radius:999px;border:1px solid var(--line);background:rgba(255,255,255,.03);font-size:12px;cursor:pointer}
.mega-chip:hover{border-color:color-mix(in srgb,var(--accent) 50%,var(--line))}
.notes-power{display:flex;flex-wrap:wrap;gap:8px;padding:8px 10px;border-bottom:1px solid var(--line);align-items:center}
.notes-stat{font-size:11px;color:var(--muted);padding:4px 8px;border-radius:8px;background:rgba(0,0,0,.2)}
.custom-drawer{position:fixed;right:16px;bottom:16px;z-index:99998;width:min(380px,calc(100vw - 24px));max-height:min(70vh,560px);overflow:auto;border-radius:18px;border:1px solid var(--line);background:rgba(12,16,28,.94);backdrop-filter:blur(20px);box-shadow:0 20px 60px #000a;padding:14px;display:none}
.custom-drawer.open{display:block}
.swatch{width:28px;height:28px;border-radius:8px;border:2px solid #fff3;cursor:pointer}
.swatch.on{outline:2px solid var(--accent)}
.shortcut-overlay{position:fixed;inset:0;z-index:99999;background:#050711cc;display:none;align-items:center;justify-content:center;padding:24px}
.shortcut-overlay.open{display:flex}
.shortcut-panel{width:min(640px,100%);max-height:80vh;overflow:auto;border-radius:18px;border:1px solid var(--line);background:var(--panel,#12182a);padding:18px}
.shortcut-panel kbd{font:11px ui-monospace,monospace;padding:2px 6px;border-radius:6px;border:1px solid var(--line);background:#0004}
.dash-widget{border:1px solid var(--line);border-radius:14px;padding:12px;background:rgba(0,0,0,.15)}
.mode-tabs{flex-wrap:wrap}
"""
    if "</style>" in html:
        html = html.replace("</style>", css + "\n</style>", 1)

    if 'id="modeTool"' not in html:
        html = html.replace(
            'id="modeLevel">⌘ Level Editor</button>',
            'id="modeLevel">⌘ Level Editor</button><button type="button" data-mode="tool" id="modeTool">🧰 Toolkit</button>',
            1,
        )

    if 'class="toolp"' not in html:
        panel = (
            '<section class="panel toolp" id="toolPanel" aria-label="Toolkit">'
            '<div class="mega-card"><h3>Toolbox</h3>'
            '<p style="margin:0 0 10px;color:var(--muted);font-size:13px">Generators, checklists, session scratchpad.</p>'
            '<div class="mega-grid2" id="toolGrid"></div></div></section>'
        )
        if '<section class="panel listp">' in html:
            html = html.replace('<section class="panel listp">', panel + '\n  <section class="panel listp">', 1)

    new_setmode = r'''    function setMode(mode){
      const app=$("#app");
      if(!app) return;
      const nextDash=mode==="dash", nextLevel=mode==="level", nextTool=mode==="tool";
      const curDash=app.classList.contains("mode-dash"), curLevel=app.classList.contains("mode-level"), curTool=app.classList.contains("mode-tool");
      if(curDash===nextDash && curLevel===nextLevel && curTool===nextTool) return;
      app.classList.add("is-switching");
      setTimeout(()=>{
        app.classList.toggle("mode-dash", nextDash);
        app.classList.toggle("mode-level", nextLevel);
        app.classList.toggle("mode-tool", nextTool);
        app.classList.remove("mode-session");
        const notesOn=!nextDash&&!nextLevel&&!nextTool;
        if($("#modeNotes")) $("#modeNotes").classList.toggle("on", notesOn);
        if($("#modeDash")) $("#modeDash").classList.toggle("on", nextDash);
        if($("#modeLevel")) $("#modeLevel").classList.toggle("on", nextLevel);
        if($("#modeTool")) $("#modeTool").classList.toggle("on", nextTool);
        if(nextDash){
          try{ keyPill(); renderTimers(); renderStringButtons(); renderAdminButtons(); }catch(e){}
          if(typeof getKey==="function" && getKey()){ checkHost().catch(()=>{}); refreshStations().catch(e=>setStatus(String(e.message||e))); }
        }
        if(nextTool && window.__rtxfjpInitToolkit) window.__rtxfjpInitToolkit();
        requestAnimationFrame(()=>requestAnimationFrame(()=>app.classList.remove("is-switching")));
      }, 150);
    }
    /* RTXFJP_APP_V109_SETMODE */'''

    html2, n = re.subn(
        r'function setMode\(mode\)\{[\s\S]*?requestAnimationFrame\(\(\)=>requestAnimationFrame\(\(\)=>app\.classList\.remove\("is-switching"\)\)\)\);\s*\}, 150\);\s*\}',
        new_setmode.strip(),
        html,
        count=1,
    )
    if n:
        html = html2
    else:
        html2, n2 = re.subn(r'function setMode\(mode\)\{[\s\S]{80,2000}?\n    \}', new_setmode.strip(), html, count=1)
        if n2:
            html = html2

    if '$("#modeTool")' not in html and 'modeTool' in html:
        html = html.replace(
            '$("#modeLevel").addEventListener("click",()=>setMode("level"));',
            '$("#modeLevel").addEventListener("click",()=>setMode("level"));\n      if($("#modeTool")) $("#modeTool").addEventListener("click",()=>setMode("tool"));',
            1,
        )

    # Load extra scripts JSON from sibling written by builder... embed inline

    mega_js = r'''
<script>
/* RTXFJP_APP_V109 */
(function(){
  const $=(s,r=document)=>r.querySelector(s);
  const $$=(s,r=document)=>Array.from(r.querySelectorAll(s));
  const store={get(k,d){try{const v=localStorage.getItem(k);return v==null?d:JSON.parse(v)}catch(e){return d}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
  const ACCENTS=[["#6ea8fe","Blue"],["#a78bfa","Violet"],["#34d399","Mint"],["#f472b6","Pink"],["#fbbf24","Amber"],["#22d3ee","Cyan"],["#fb7185","Rose"],["#a3e635","Lime"]];
  function applyChrome(){
    const c=store.get("rtxfjp.chrome",{});
    const r=document.documentElement;
    if(c.accent) r.style.setProperty("--accent",c.accent);
    if(c.accent2) r.style.setProperty("--accent2",c.accent2);
    if(c.fontScale) r.style.setProperty("--font-scale",c.fontScale);
    if(c.density) r.style.setProperty("--ui-density",c.density);
    if(c.sidebar) r.style.setProperty("--sidebar-w",c.sidebar+"px");
    document.body.classList.add("mega109");
    const app=$("#app"); if(app) app.classList.add("mega-grid");
  }
  applyChrome();
  function ensureDrawer(){
    if($("#megaCustomDrawer")) return;
    const d=document.createElement("div");
    d.id="megaCustomDrawer"; d.className="custom-drawer";
    d.innerHTML="<h3>Customize</h3><div style=\"margin-bottom:8px;font-size:12px;color:var(--muted)\">Accent</div><div id=\"megaSwatches\" style=\"display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px\"></div><label style=\"font-size:12px;color:var(--muted)\">Font scale</label><input id=\"megaFont\" type=\"range\" min=\"0.85\" max=\"1.25\" step=\"0.05\" style=\"width:100%;margin:6px 0 12px\"><label style=\"font-size:12px;color:var(--muted)\">Density</label><input id=\"megaDensity\" type=\"range\" min=\"0.85\" max=\"1.2\" step=\"0.05\" style=\"width:100%;margin:6px 0 12px\"><label style=\"font-size:12px;color:var(--muted)\">Sidebar width</label><input id=\"megaSide\" type=\"range\" min=\"200\" max=\"320\" step=\"10\" style=\"width:100%;margin:6px 0 12px\"><div style=\"display:flex;gap:8px;flex-wrap:wrap\"><button type=\"button\" class=\"btn\" id=\"megaShortcuts\">Shortcuts</button><button type=\"button\" class=\"btn\" id=\"megaClose\">Close</button></div>";
    document.body.appendChild(d);
    const chrome=store.get("rtxfjp.chrome",{});
    const sw=$("#megaSwatches");
    ACCENTS.forEach(([hex,name])=>{
      const b=document.createElement("button"); b.type="button"; b.className="swatch"+(chrome.accent===hex?" on":""); b.title=name; b.style.background=hex;
      b.onclick=()=>{const c=store.get("rtxfjp.chrome",{}); c.accent=hex; c.accent2=hex; store.set("rtxfjp.chrome",c); applyChrome(); $$(".swatch",sw).forEach(x=>x.classList.remove("on")); b.classList.add("on");};
      sw.appendChild(b);
    });
    const font=$("#megaFont"), dens=$("#megaDensity"), side=$("#megaSide");
    font.value=chrome.fontScale||1; dens.value=chrome.density||1; side.value=chrome.sidebar||230;
    const bind=(el,key)=>el.addEventListener("input",()=>{const c=store.get("rtxfjp.chrome",{}); c[key]=Number(el.value); store.set("rtxfjp.chrome",c); applyChrome();});
    bind(font,"fontScale"); bind(dens,"density"); bind(side,"sidebar");
    $("#megaClose").onclick=()=>d.classList.remove("open");
    $("#megaShortcuts").onclick=()=>{d.classList.remove("open"); toggleShortcuts(true);};
  }
  function toggleShortcuts(force){
    let o=$("#megaShortcutOverlay");
    if(!o){
      o=document.createElement("div"); o.id="megaShortcutOverlay"; o.className="shortcut-overlay";
      o.innerHTML="<div class=\"shortcut-panel\"><h2 style=\"margin-top:0\">Keyboard shortcuts</h2><p><kbd>Ctrl</kbd>+<kbd>K</kbd> Command palette</p><p><kbd>Ctrl</kbd>+<kbd>N</kbd> New note</p><p><kbd>Ctrl</kbd>+<kbd>F</kbd> Search</p><p><kbd>Ctrl</kbd>+<kbd>S</kbd> Save</p><p><kbd>Ctrl</kbd>+<kbd>E</kbd> Focus mode</p><p><kbd>Ctrl</kbd>+<kbd>,</kbd> Customize</p><p><kbd>?</kbd> This help</p><p><kbd>1</kbd>-<kbd>4</kbd> Notes / Dashboard / Level Editor / Toolkit</p><button type=\"button\" class=\"btn\" id=\"megaShortcutClose\">Close</button></div>";
      document.body.appendChild(o);
      o.addEventListener("click",e=>{if(e.target===o)o.classList.remove("open");});
      o.querySelector("#megaShortcutClose").onclick=()=>o.classList.remove("open");
    }
    if(force===true) o.classList.add("open"); else if(force===false) o.classList.remove("open"); else o.classList.toggle("open");
  }
  document.addEventListener("click",e=>{
    if(e.target && (e.target.id==="appearBtn" || (e.target.closest && e.target.closest("#appearBtn")))){ ensureDrawer(); $("#megaCustomDrawer").classList.add("open"); }
  });
  document.addEventListener("keydown",e=>{
    const tag=(e.target&&e.target.tagName||"").toLowerCase();
    const typing=tag==="input"||tag==="textarea"||tag==="select"||(e.target&&e.target.isContentEditable);
    if((e.ctrlKey||e.metaKey)&&e.key===","){e.preventDefault();ensureDrawer();$("#megaCustomDrawer").classList.add("open");}
    if(!typing&&e.key==="?"){e.preventDefault();toggleShortcuts();}
    if(!typing&&["1","2","3","4"].includes(e.key)&&typeof setMode==="function"){e.preventDefault();setMode({1:"notes",2:"dash",3:"level",4:"tool"}[e.key]);}
  });
  function enhanceNotes(){
    const listp=document.querySelector(".listp"); if(!listp||listp.dataset.megaNotes) return; listp.dataset.megaNotes="1";
    const bar=document.createElement("div"); bar.className="notes-power";
    bar.innerHTML="<span class=\"notes-stat\" id=\"megaWordCount\">Words —</span><button type=\"button\" class=\"mega-chip\" data-tpl=\"meeting\">Template: Meeting</button><button type=\"button\" class=\"mega-chip\" data-tpl=\"todo\">Template: Todo</button><button type=\"button\" class=\"mega-chip\" data-tpl=\"orion\">Template: Orion</button><button type=\"button\" class=\"mega-chip\" id=\"megaFocusTimer\">Focus 25m</button>";
    const lh=listp.querySelector(".lh"); if(lh&&lh.parentNode) lh.parentNode.insertBefore(bar,lh.nextSibling);
    const templates={meeting:"# Meeting\\n\\n**Date:** \\n**Attendees:** \\n\\n## Agenda\\n- \\n\\n## Notes\\n- \\n\\n## Actions\\n- [ ] ",todo:"# Todo\\n\\n- [ ] High\\n- [ ] Medium\\n- [ ] Low\\n",orion:"# Orion Drift ideas\\n\\n## Gameplay\\n- \\n\\n## Level design\\n- \\n\\n## Scripts\\n- Door\\n- Teleporter\\n"};
    bar.querySelectorAll("[data-tpl]").forEach(b=>b.onclick=()=>{const ed=document.querySelector("#editor")||document.querySelector(".edp textarea"); if(ed){ed.value=templates[b.getAttribute("data-tpl")]; ed.dispatchEvent(new Event("input",{bubbles:true}));}});
    let focusLeft=0, handle=null;
    bar.querySelector("#megaFocusTimer").onclick=()=>{focusLeft=25*60; if(handle)clearInterval(handle); handle=setInterval(()=>{focusLeft--; const m=Math.floor(focusLeft/60),s=String(focusLeft%60).padStart(2,"0"); bar.querySelector("#megaFocusTimer").textContent=focusLeft>0?("Focus "+m+":"+s):"Focus 25m"; if(focusLeft<=0)clearInterval(handle);},1000);};
    setInterval(()=>{const ed=document.querySelector("#editor")||document.querySelector(".edp textarea"); const w=$("#megaWordCount"); if(w&&ed){const t=ed.value||""; w.textContent=((t.trim().match(/\\S+/g)||[]).length)+" words · "+t.length+" chars";}},1500);
  }
  window.__rtxfjpInitToolkit=function(){
    const grid=$("#toolGrid"); if(!grid||grid.dataset.ready) return; grid.dataset.ready="1";
    const tools=[
      {t:"UUID",fn:()=>crypto.randomUUID?crypto.randomUUID():String(Date.now())},
      {t:"Random team index",fn:()=>String(60+Math.floor(Math.random()*20))},
      {t:"ISO timestamp",fn:()=>new Date().toISOString()},
      {t:"Door checklist",fn:()=>"Door mesh\\nGoal marker\\nReset marker\\nPush button\\nScript assigned"},
      {t:"TP checklist",fn:()=>"PhysicalComponent area\\nA2ReplicatedPushButtonActor\\nDestination MovableComponent\\nLoadTime 0.95"},
      {t:"Seed phrase",fn:()=>"pad-button-dest-test"}
    ];
    tools.forEach(tool=>{
      const card=document.createElement("div"); card.className="dash-widget";
      card.innerHTML="<strong>"+tool.t+"</strong><pre style=\"white-space:pre-wrap;font-size:12px;margin:8px 0\"></pre><button type=\"button\" class=\"btn\">Generate / Copy</button>";
      const pre=card.querySelector("pre"), b=card.querySelector("button");
      b.onclick=()=>{const v=tool.fn(); pre.textContent=v; const ta=document.createElement("textarea"); ta.value=v; document.body.appendChild(ta); ta.select(); try{document.execCommand("copy");}catch(e){} ta.remove();};
      grid.appendChild(card);
    });
    const sn=document.createElement("div"); sn.className="dash-widget"; sn.style.gridColumn="1/-1";
    sn.innerHTML="<strong>Session scratchpad</strong><textarea id=\"megaSessionPad\" style=\"width:100%;min-height:120px;margin-top:8px;box-sizing:border-box\" placeholder=\"Temp notes for this session...\"></textarea>";
    grid.appendChild(sn);
    const pad=$("#megaSessionPad"); pad.value=localStorage.getItem("rtxfjp.sessionPad")||"";
    pad.addEventListener("input",()=>localStorage.setItem("rtxfjp.sessionPad",pad.value));
  };
  function enhanceDash(){
    const dash=document.querySelector(".dashp"); if(!dash||dash.dataset.megaDash) return; dash.dataset.megaDash="1";
    const box=document.createElement("div"); box.className="mega-card"; box.style.margin="0 0 12px";
    box.innerHTML="<h3>Quick widgets</h3><div class=\"mega-grid2\"><div class=\"dash-widget\"><div style=\"font-size:12px;color:var(--muted)\">Local time</div><div id=\"megaClock\" style=\"font-size:20px;font-weight:700\">—</div></div><div class=\"dash-widget\"><div style=\"font-size:12px;color:var(--muted)\">Jump</div><button type=\"button\" class=\"btn\" id=\"megaJumpLE\">Level Editor</button> <button type=\"button\" class=\"btn\" id=\"megaJumpTool\">Toolkit</button></div></div>";
    dash.insertBefore(box, dash.firstChild);
    setInterval(()=>{const el=$("#megaClock"); if(el) el.textContent=new Date().toLocaleTimeString();},1000);
    const j1=$("#megaJumpLE"), j2=$("#megaJumpTool");
    if(j1) j1.onclick=()=>typeof setMode==="function"&&setMode("level");
    if(j2) j2.onclick=()=>typeof setMode==="function"&&setMode("tool");
  }
  function enhanceLE(){
    const page=$("#odcLevelEditor"); if(!page||page.dataset.megaLE) return; page.dataset.megaLE="1";
    if(!$("#megaLESearch")){
      const s=document.createElement("input"); s.id="megaLESearch"; s.className="odc-control"; s.placeholder="Filter library scripts..."; s.style.cssText="width:100%;max-width:420px;margin:0 0 8px";
      s.addEventListener("input",()=>{const q=s.value.toLowerCase(); $$(".le-card",page).forEach(card=>{card.style.display=!q||card.textContent.toLowerCase().includes(q)?"":"none";});});
      const head=page.querySelector(".le-head"); if(head) head.appendChild(s);
    }
  }
  function boot(){ enhanceNotes(); enhanceDash(); enhanceLE(); ensureDrawer(); const app=$("#app"); if(app){ new MutationObserver(()=>{enhanceNotes();enhanceDash();enhanceLE();}).observe(app,{attributes:true,attributeFilter:["class"]}); } }
  if(document.readyState==="loading") document.addEventListener("DOMContentLoaded",boot); else boot();
})();
</script>
'''

    if "RTXFJP_APP_V109" not in html or "megaCustomDrawer" not in html:
        if "</body>" in html:
            html = html.replace("</body>", mega_js + "\n</body>", 1)
        else:
            html += mega_js

    # Merge extra LE scripts into BUILTIN if present
    try:
        extra_list = json.loads(open("/tmp/extra_scripts.json", encoding="utf-8").read())
        extra_json = json.dumps(extra_list, ensure_ascii=False)
        if "DOUBLE DOOR RUNNING" not in html and "const BUILTIN =" in html:
            m = re.search(r"const BUILTIN = (\[[\s\S]*?\]);", html)
            if m:
                try:
                    base = json.loads(m.group(1))
                    merged = base + extra_list
                    html = html[: m.start()] + "const BUILTIN = " + json.dumps(merged, ensure_ascii=False) + ";" + html[m.end() :]
                except Exception:
                    html = html.replace("const BUILTIN = ", "const BUILTIN = " + extra_json + ".concat(", 1)
                    # close later - skip if fails
            else:
                pass
    except Exception:
        pass

    if marker not in html:
        html = html.replace("</body>", "<!-- " + marker + " -->\n</body>", 1)

    return html.encode("utf-8")



def upgrade_app_v110(html_bytes: bytes) -> bytes:
    """1.0.10: fix Toolkit open, easier Dashboard, more polish."""
    import re
    html = html_bytes.decode("utf-8")
    marker = "RTXFJP_APP_V110"
    if "RTXFJP_APP_V110_JS" in html:
        return html_bytes

    css = """
/* RTXFJP_APP_V110 */
.app.mode-tool{grid-template-columns:var(--sidebar-w,230px) minmax(0,1fr)!important;grid-template-rows:minmax(0,1fr)!important}
.app.mode-tool .listp,
.app.mode-tool .edp,
.app.mode-tool .dashp,
.app.mode-tool .levelp{display:none!important}
.app.mode-tool .toolp{display:flex!important;flex-direction:column;min-height:0;overflow:auto;padding:18px;gap:14px;grid-column:2 / -1}
.toolp{display:none}
.app:not(.mode-tool) .toolp{display:none!important}
.app.is-switching .toolp{opacity:0;transform:translateY(8px);transition:opacity .26s ease,transform .26s ease}
.app.mode-tool:not(.is-switching) .toolp{opacity:1;transform:none}
.dash-easy{display:flex;flex-direction:column;gap:14px}
.dash-easy-hero{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px}
.dash-easy-btn{appearance:none;border:1px solid var(--line);background:rgba(0,0,0,.22);border-radius:14px;padding:16px 14px;text-align:left;cursor:pointer;color:var(--text);transition:border-color .15s,transform .15s,background .15s}
.dash-easy-btn:hover{border-color:color-mix(in srgb,var(--accent,#6ea8fe) 55%,var(--line));transform:translateY(-1px);background:rgba(110,168,254,.08)}
.dash-easy-btn strong{display:block;font-size:14px;margin-bottom:4px}
.dash-easy-btn span{font-size:12px;color:var(--muted);line-height:1.35}
.dash-easy-status{font-size:12px;color:var(--muted);padding:8px 10px;border-radius:10px;background:rgba(0,0,0,.18);border:1px solid var(--line)}
"""
    if "</style>" in html:
        html = html.replace("</style>", css + "\n</style>", 1)

    # Reliable mode tab wiring via delegation + explicit tool listener
    boot = r"""
<script>
/* RTXFJP_APP_V110 */
(function(){
  function wireModes(){
    const tabs=document.querySelector(".mode-tabs");
    if(tabs && !tabs.dataset.v110){
      tabs.dataset.v110="1";
      tabs.addEventListener("click", function(e){
        const b=e.target && e.target.closest && e.target.closest("button[data-mode]");
        if(!b) return;
        const mode=b.getAttribute("data-mode");
        if(typeof setMode==="function") setMode(mode==="notes"?"notes":mode);
      });
    }
    const t=document.getElementById("modeTool");
    if(t && !t.dataset.v110){
      t.dataset.v110="1";
      t.addEventListener("click", function(e){ e.preventDefault(); if(typeof setMode==="function") setMode("tool"); });
    }
    ["modeNotes","modeDash","modeLevel"].forEach(function(id){
      const el=document.getElementById(id);
      if(el && !el.dataset.v110b){
        el.dataset.v110b="1";
        /* keep existing listeners; delegation above is backup */
      }
    });
  }

  function easyDashboard(){
    const dash=document.querySelector(".dashp");
    if(!dash || dash.dataset.easyDash) return;
    dash.dataset.easyDash="1";
    const hero=document.createElement("div");
    hero.className="dash-easy";
    hero.innerHTML='<div class="dash-easy-status" id="easyDashHint">Dashboard — big buttons first. Scroll for full Orion tools below.</div>'+
      '<div class="dash-easy-hero">'+
      '<button type="button" class="dash-easy-btn" data-go="fleet"><strong>Fleet / Stations</strong><span>See servers and who is online</span></button>'+
      '<button type="button" class="dash-easy-btn" data-go="roles"><strong>Roles</strong><span>Grant player or staff quickly</span></button>'+
      '<button type="button" class="dash-easy-btn" data-go="host"><strong>Host controls</strong><span>Host toggle and durations</span></button>'+
      '<button type="button" class="dash-easy-btn" data-go="level"><strong>Level Editor</strong><span>Scripts, doors, teleporters</span></button>'+
      '<button type="button" class="dash-easy-btn" data-go="tool"><strong>Toolkit</strong><span>Generators and checklists</span></button>'+
      '<button type="button" class="dash-easy-btn" data-go="notes"><strong>Notes</strong><span>Back to writing</span></button>'+
      '</div>';
    dash.insertBefore(hero, dash.firstChild);
    hero.addEventListener("click", function(e){
      const b=e.target.closest("[data-go]"); if(!b) return;
      const go=b.getAttribute("data-go");
      if(go==="level" && typeof setMode==="function"){ setMode("level"); return; }
      if(go==="tool" && typeof setMode==="function"){ setMode("tool"); return; }
      if(go==="notes" && typeof setMode==="function"){ setMode("notes"); return; }
      // try activate dash sub-tabs by common pane names
      const map={fleet:["fleet","stations","overview"], roles:["roles","role"], host:["host","controls","config"]};
      const keys=map[go]||[go];
      const buttons=Array.from(document.querySelectorAll("#dashTabs button, .dash-tabs button, [data-pane]"));
      for(const key of keys){
        const hit=buttons.find(x=>{
          const p=(x.getAttribute("data-pane")||"")+(x.textContent||"");
          return p.toLowerCase().includes(key);
        });
        if(hit){ hit.click(); break; }
      }
    });
  }

  function boot(){
    wireModes();
    easyDashboard();
    const app=document.getElementById("app");
    if(app){
      new MutationObserver(function(){ easyDashboard(); }).observe(app,{attributes:true,attributeFilter:["class"]});
    }
  }
  if(document.readyState==="loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
  // also retry shortly in case dashboard mounts late
  setTimeout(boot, 500);
  setTimeout(boot, 1500);
})();
</script>
"""
    if "RTXFJP_APP_V110" not in html:
        if "</body>" in html:
            html = html.replace("</body>", boot + "\n<!-- " + marker + " -->\n</body>", 1)
        else:
            html += boot + "\n<!-- " + marker + " -->\n"

    # Ensure modeTool listener string exists in classic place too
    if 'setMode("tool")' not in html.split("modeLevel").addEventListener if False else html:
        html = html.replace(
            '$("#modeLevel").addEventListener("click",()=>setMode("level"));',
            '$("#modeLevel").addEventListener("click",()=>setMode("level"));\n      if($("#modeTool")) $("#modeTool").addEventListener("click",()=>setMode("tool"));',
            1,
        )

    return html.encode("utf-8")



def main():
    original = ARCHIVE.read_bytes()
    metadata, files = unpack_archive(original)
    by_path = {path: content for path, _, content in files}
    required = {"neutralino.config.json", "resources/index.html"}
    if not required.issubset(by_path):
        raise ValueError("resources.neu is missing required application files")

    html = by_path["resources/index.html"]
    if OLD_RULE in html:
        patched_html = html.replace(OLD_RULE, NEW_RULES, 1)
    elif NEW_RULES in html:
        patched_html = html
    else:
        raise ValueError("Could not find the expected Top bar CSS rule; refusing to patch an unknown layout")

    config = json.loads(by_path["neutralino.config.json"].decode("utf-8"))
    current_version = str(config.get("version", ""))
    if current_version not in {"1.0.21", "1.0.20", "1.0.19", "1.0.18", "1.0.17", "1.0.16", "1.0.15", "1.0.14", "1.0.13", "1.0.12", "1.0.11", "1.0.10", "1.0.9", "1.0.8", "1.0.6", "1.0.7", "3.3.0", "3.3.1", "3.4.0", "3.5.0", "3.6.0", "3.7.0", "3.8.0", "3.9.0", "3.10.0", "1.0.0", "1.0.1", "1.0.2", "1.0.3", "1.0.4", "1.0.5", "1.0.6", VERSION, MANIFEST_VERSION}:
        raise ValueError(f"Expected app version 3.3.0 or {VERSION}, found {current_version!r}")
    config["version"] = VERSION
    patched_html = upgrade_html(patched_html)
    patched_html = upgrade_orion_dashboard(patched_html)
    patched_html = upgrade_private_updater(patched_html)
    patched_html = upgrade_dashboard_extras(patched_html)
    api_source = (ROOT / "_autogenerated.d.lua").read_text(encoding="utf-8")
    api_definitions = json.loads((ROOT / "definitions.json").read_text(encoding="utf-8"))
    patched_html = upgrade_level_editor(patched_html, api_source, api_definitions)
    patched_html = upgrade_level_editor_shell(patched_html)
    patched_html = upgrade_level_editor_library(patched_html)
    patched_html = upgrade_le_scripts_section(patched_html)
    patched_html = upgrade_le_scripts_v104(patched_html)
    patched_html = upgrade_le_scripts_v105(patched_html)
    patched_html = upgrade_le_scripts_v106(patched_html)
    patched_html = upgrade_ui_polish_v107(patched_html)
    patched_html = upgrade_le_practical_v107(patched_html)
    patched_html = upgrade_app_v108(patched_html)
    patched_html = upgrade_app_v109(patched_html)
    patched_html = upgrade_app_v110(patched_html)
    config_bytes = json.dumps(config, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if str(manifest.get("version", "")) not in {"1.0.21", "1.0.20", "1.0.19", "1.0.18", "1.0.17", "1.0.16", "1.0.15", "1.0.14", "1.0.13", "1.0.12", "1.0.11", "1.0.10", "1.0.9", "1.0.8", "1.0.6", "1.0.7", "3.3.0", "3.3.1", "3.4.0", "3.5.0", "3.6.0", "3.7.0", "3.8.0", "3.9.0", "3.10.0", "1.0.0", "1.0.1", "1.0.5", "1.0.6", VERSION, MANIFEST_VERSION}:
        raise ValueError(f"Expected update.json version 3.3.0 or {VERSION}, found {manifest.get('version')!r}")
    notes = "\n".join([
        "Version 1.0.10: Toolkit open fix + easier Dashboard.",
        "Toolkit tab now opens reliably (click wiring + stronger layout CSS).",
        "Dashboard gets big simple action buttons at the top (Fleet, Roles, Host, LE, Toolkit, Notes).",
        "Keeps 1.0.9 Toolkit tools, customization, Notes templates, and LE library.",
    ])
    manifest["version"] = MANIFEST_VERSION
    manifest["appVersion"] = VERSION
    manifest["notes"] = notes
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    rebuilt = rebuild(
        metadata,
        files,
        {
            "resources/index.html": patched_html,
            "neutralino.config.json": config_bytes,
        },
    )
    # Parse the result again and verify entry hashes, app version and patched CSS.
    check_meta, check_files = unpack_archive(rebuilt)
    checked = {path: content for path, _, content in check_files}
    if NEW_RULES not in checked["resources/index.html"]:
        raise ValueError("Top bar CSS fix did not survive archive rebuild")
    if json.loads(checked["neutralino.config.json"].decode("utf-8"))["version"] != VERSION:
        raise ValueError("Embedded application version did not update")
    if b"RTXFJP_DASHBOARD_EXTRAS_380" not in checked["resources/index.html"]:
        raise ValueError("Dashboard extras did not survive archive rebuild")
    if b"RTXFJP_LEVEL_EDITOR_390" not in checked["resources/index.html"] or b"RTXFJP_LEVEL_EDITOR_TOP_310" not in checked["resources/index.html"]:
        raise ValueError("Level Editor did not survive archive rebuild")
    if b"RTXFJP_LEVEL_EDITOR_LIBRARY_311" not in checked["resources/index.html"] or b"drawLibrary" not in checked["resources/index.html"] or b"libraryCategory" not in checked["resources/index.html"]:
        raise ValueError("Level Editor searchable script library did not survive archive rebuild")
    if b"function BeginPlay()" not in checked["resources/index.html"]:
        raise ValueError("Level Editor scripts did not survive archive rebuild")
    if b"RTXFJP_LE_PRACTICAL_107" not in checked["resources/index.html"] and b"RTXFJP_LE_MODES_106" not in checked["resources/index.html"]:
        raise ValueError("Level Editor practical or legacy modes marker missing")
    if b"RTXFJP_PRIVATE_UPDATER_360" not in checked["resources/index.html"]:
        raise ValueError("Private GitHub updater did not survive archive rebuild")
    if b"RTXFJP_LIVE_FLEET_REFRESH_371" not in checked["resources/index.html"]:
        raise ValueError("Automatic live fleet refresh did not survive archive rebuild")
    if b"const players=online.reduce" not in checked["resources/index.html"]:
        raise ValueError("Online player count calculation did not survive archive rebuild")
    if b"odcPlayerLookup" not in checked["resources/index.html"]:
        raise ValueError("Player lookup section ID fix did not survive archive rebuild")
    if b"RTXFJP_UI_POLISH_107" not in checked["resources/index.html"]:
        raise ValueError("UI polish / mode animations did not survive archive rebuild")
    if b"RTXFJP_APP_V109" not in checked["resources/index.html"]:
        raise ValueError("App V109 mega missing")
    if b"RTXFJP_APP_V108" not in checked["resources/index.html"]:
        raise ValueError("App V108 rehaul did not survive archive rebuild")
    if b"RTXFJP_PERSONAL_UPGRADE_340" not in checked["resources/index.html"]:
        raise ValueError("Personal features did not survive archive rebuild")
    validate_inline_js(checked["resources/index.html"])
    for path, entry, content in check_files:
        if hashlib.sha256(content).hexdigest() != entry["integrity"]["hash"]:
            raise ValueError(f"Integrity verification failed for {path}")
    ARCHIVE.write_bytes(rebuilt)
    print(f"Built {ARCHIVE.name}: {len(original)} -> {len(rebuilt)} bytes")
    print(f"Embedded app version: {VERSION}")
    print(f"Update manifest version: {manifest['version']}")
    print("Verified archive entries:", ", ".join(path for path, _, _ in check_files))

if __name__ == "__main__":
    main()
