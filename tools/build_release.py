#!/usr/bin/env python3
"""Build the 3.6.0 private-repository updater upgrade."""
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
VERSION = "3.8.0"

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
    Promise.resolve(refreshStations())
      .catch(err=>{if(typeof setStatus==="function")setStatus(String(err&&err.message||"Live fleet refresh failed"));})
      .finally(()=>{odcLiveRefreshBusy=false;});
  }
  refreshLiveFleet();
  setInterval(refreshLiveFleet,15000);"""
            html = html.replace(live_anchor, live_refresh, 1)
        html = html.replace('p.textContent=on?"Saved":"Not set";', 'p.textContent=on?"In memory":"Not set";', 1)
        html = html.replace('id="odcStationCount">—</span>', 'id="odcTableCount">—</span>', 1)
        html = html.replace('put("odcStationCount",rows.length+" stations shown");', 'put("odcStationCount",rows.length+" stations");put("odcTableCount",rows.length+" shown");', 1)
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
        return html_bytes
    old = """    const raw = (repo, file) => "https://raw.githubusercontent.com/" + repo + "/main/" + file;
    async function check(){
      const repo = repoOf();
      emit({ type:"checking" });
      try {
        const r = await fetch(raw(repo, "update.json") + "?t=" + Date.now(), { cache:"no-store" });
        if (!r.ok) throw new Error("Couldn't find update.json in that repo (is it public?)");
        const m = await r.json();
        if (!m || !m.version) throw new Error("update.json looks wrong.");
        lastVersion = String(m.version);
        lastNotes = String(m.notes || m.changelog || "").trim();
        if (cmp(lastVersion, cur()) > 0) {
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
        lastVersion = String(m.version);
        lastNotes = String(m.notes || m.changelog || "").trim();
        if (cmp(lastVersion, cur()) > 0) emit({ type:"available", version:lastVersion, notes:lastNotes });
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

def upgrade_quick_tools(html_bytes: bytes) -> bytes:
    html = html_bytes.decode("utf-8")
    marker = "RTXFJP_QUICKTOOLS_380"
    if marker in html:
        return html_bytes
    style = """
/* RTXFJP_QUICKTOOLS_380 */
#quickTools{position:fixed;inset:0;z-index:100001;background:#050711c9;backdrop-filter:blur(9px);display:none;align-items:center;justify-content:center;padding:16px}
#quickTools.open{display:flex}
#quickTools .qt-box{width:min(850px,100%);max-height:90vh;overflow:auto;background:var(--panel,#171b29);color:var(--text);border:1px solid var(--line);border-radius:18px;padding:18px;box-shadow:0 25px 90px #0009}
#quickTools .qt-head{display:flex;align-items:center;gap:10px;margin-bottom:14px}
#quickTools .qt-head h2{font-size:18px;margin:0}#quickTools .qt-head .sp{flex:1}
#quickTools .qt-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:9px}
#quickTools .qt-card{border:1px solid var(--line);border-radius:12px;padding:12px;background:var(--glass2);color:var(--text);text-align:left;cursor:pointer}
#quickTools .qt-card b{display:block;font-size:13px;margin-bottom:5px}#quickTools .qt-card small{color:var(--muted);font-size:11px}
#quickTools .qt-field{width:100%;box-sizing:border-box;margin:7px 0;padding:10px;border:1px solid var(--line);border-radius:9px;background:var(--glass2);color:var(--text)}
#quickTools textarea.qt-field{min-height:120px}#quickTools .qt-output{white-space:pre-wrap;overflow-wrap:anywhere;padding:12px;border:1px solid var(--line);border-radius:9px;min-height:35px;margin:8px 0;font:12px/1.5 monospace}
@media(max-width:560px){#quickTools{padding:5px}#quickTools .qt-box{max-height:96vh;padding:12px}}
"""
    if html.count("</style>") < 1 or html.count("</body>") != 1:
        raise ValueError("Quick Tools insertion points missing")
    html = html.replace("</style>", style + "\\n</style>", 1)
    button = '<button class="btn" id="quickToolsOpen" type="button">✦ Quick tools</button>'
    if 'id="quickToolsOpen"' not in html:
        anchor = '<button class="btn" id="appearBtn">'
        if html.count(anchor) != 1:
            raise ValueError("Quick Tools button anchor missing")
        html = html.replace(anchor, button + "\\n      " + anchor, 1)
    block = """
<div id="quickTools" aria-hidden="true"><section class="qt-box" role="dialog" aria-modal="true" aria-label="Quick tools">
<div class="qt-head"><h2>✦ Quick tools</h2><span class="sp"></span><button class="icon" id="quickToolsClose" type="button">✕</button></div>
<div id="qtHome" class="qt-grid">
<button class="qt-card" data-qt="calc"><b>Calculator</b><small>Fast arithmetic</small></button>
<button class="qt-card" data-qt="timer"><b>Focus timer</b><small>25-minute focus and breaks</small></button>
<button class="qt-card" data-qt="text"><b>Text toolkit</b><small>Case, word count, sort and clean</small></button>
<button class="qt-card" data-qt="json"><b>JSON formatter</b><small>Validate, format and minify</small></button>
<button class="qt-card" data-qt="scratch"><b>Scratchpad</b><small>Autosaved local notes</small></button>
<button class="qt-card" data-qt="picker"><b>Random picker</b><small>Choose from a list</small></button>
<button class="qt-card" data-qt="password"><b>Password generator</b><small>Generate locally</small></button>
<button class="qt-card" data-qt="date"><b>Date calculator</b><small>Days between dates</small></button>
<button class="qt-card" data-qt="units"><b>Unit converter</b><small>Length, weight and temperature</small></button>
<button class="qt-card" data-qt="color"><b>Colour picker</b><small>Choose and copy a HEX colour</small></button>
<button class="qt-card" data-qt="count"><b>Countdown</b><small>Days until a date</small></button>
<button class="qt-card" data-qt="dice"><b>Dice & coin</b><small>Roll or flip</small></button>
</div><div id="qtWork" hidden></div></section></div>
<script>
(function(){
/* RTXFJP_QUICKTOOLS_380 */
var root=document.getElementById("quickTools");if(!root||root.dataset.ready)return;root.dataset.ready="1";
var home=document.getElementById("qtHome"),work=document.getElementById("qtWork"),tick=null,seconds=1500;
function el(tag,attrs,txt){var n=document.createElement(tag);Object.keys(attrs||{}).forEach(function(k){n.setAttribute(k,attrs[k])});if(txt!==undefined)n.textContent=txt;return n}
function field(id,placeholder,value,area){var n=el(area?"textarea":"input",{id:id,class:"qt-field",placeholder:placeholder});if(value!==undefined)n.value=value;return n}
function output(){var n=document.getElementById("qtResult");return n}
function show(id){
home.hidden=true;work.hidden=false;work.innerHTML="";var back=el("button",{class:"btn",type:"button"},"← Tools");back.addEventListener("click",function(){work.hidden=true;home.hidden=false});work.appendChild(back);
var titles={calc:"Calculator",timer:"Focus timer",text:"Text toolkit",json:"JSON formatter",scratch:"Scratchpad",picker:"Random picker",password:"Password generator",date:"Date calculator",units:"Unit converter",color:"Colour picker",count:"Countdown",dice:"Dice & coin"};
work.appendChild(el("h3",{},titles[id]));var result=el("div",{class:"qt-output",id:"qtResult"},"Result appears here."); 
if(id==="calc"){work.appendChild(field("qtA","First number",""));work.appendChild(field("qtOp","Operator (+ - * /)","+"));work.appendChild(field("qtB","Second number",""));work.appendChild(el("button",{class:"btn", "data-run":"calc"},"Calculate"));}
if(id==="timer"){work.appendChild(el("h2",{id:"qtClock"},"25:00"));work.appendChild(el("button",{class:"btn","data-run":"start"},"Start / pause"));work.appendChild(el("button",{class:"btn","data-run":"reset"},"Reset"));}
if(id==="text"){work.appendChild(field("qtText","Enter text","",true));["upper","lower","words","sort","unique"].forEach(function(a){work.appendChild(el("button",{class:"btn","data-run":a},a));});}
if(id==="json"){work.appendChild(field("qtJson","Paste JSON","",true));work.appendChild(el("button",{class:"btn","data-run":"pretty"},"Format"));work.appendChild(el("button",{class:"btn","data-run":"minify"},"Minify"));}
if(id==="scratch"){var s=field("qtScratch","Scratchpad","",true);try{s.value=localStorage.getItem("rtxfjp.quick.scratch")||""}catch(e){}s.addEventListener("input",function(){try{localStorage.setItem("rtxfjp.quick.scratch",s.value)}catch(e){}});work.appendChild(s);work.appendChild(el("small",{},"Saved on this device as you type."));}
if(id==="picker"){work.appendChild(field("qtList","One choice per line","",true));work.appendChild(el("button",{class:"btn","data-run":"pick"},"Pick one"));}
if(id==="password"){work.appendChild(field("qtLen","Length (8–128)","20"));work.appendChild(el("button",{class:"btn","data-run":"pass"},"Generate"));}
if(id==="date"){work.appendChild(field("qtDateA","Start date",new Date().toISOString().slice(0,10)));work.appendChild(field("qtDateB","End date",new Date().toISOString().slice(0,10)));work.appendChild(el("button",{class:"btn","data-run":"datediff"},"Calculate days"));}
if(id==="units"){work.appendChild(field("qtVal","Value","1"));var sel=el("select",{class:"qt-field",id:"qtUnit"});[["length","Metres to feet"],["weight","Kg to pounds"],["temp","Celsius to Fahrenheit"]].forEach(function(x){sel.appendChild(el("option",{value:x[0]},x[1]))});work.appendChild(sel);work.appendChild(el("button",{class:"btn","data-run":"convert"},"Convert"));}
if(id==="color"){var c=el("input",{type:"color",id:"qtColor",class:"qt-field",value:"#7c5cff"});work.appendChild(c);work.appendChild(el("button",{class:"btn","data-run":"color"},"Show HEX"));}
if(id==="count"){work.appendChild(field("qtTarget","Target date",new Date().toISOString().slice(0,10)));work.appendChild(el("button",{class:"btn","data-run":"count"},"Days remaining"));}
if(id==="dice"){work.appendChild(el("button",{class:"btn","data-run":"dice"},"Roll d6"));work.appendChild(el("button",{class:"btn","data-run":"coin"},"Flip coin"));}
work.appendChild(result);
}
function run(a){
var r=output(),v=function(id){var n=document.getElementById(id);return n?n.value:""};
try{
if(a==="calc"){var x=Number(v("qtA")),y=Number(v("qtB")),op=v("qtOp");if(!Number.isFinite(x)||!Number.isFinite(y))throw Error("Enter valid numbers");if(op==="/"&&y===0)throw Error("Cannot divide by zero");if(!["+","-","*","/"].includes(op))throw Error("Use + - * or /");r.textContent=({"+":x+y,"-":x-y,"*":x*y,"/":x/y})[op]}
if(["upper","lower","words","sort","unique"].includes(a)){var s=v("qtText"),lines=s.split(/\\r?\\n/);r.textContent=a==="upper"?s.toUpperCase():a==="lower"?s.toLowerCase():a==="words"?(s.trim().match(/\\S+/g)||[]).length+" words · "+s.length+" characters":a==="sort"?lines.sort().join("\\n"):[...new Set(lines)].join("\\n")}
if(a==="pretty"||a==="minify"){var j=JSON.parse(v("qtJson"));r.textContent=JSON.stringify(j,null,a==="pretty"?2:0)}
if(a==="pick"){var choices=v("qtList").split(/\\r?\\n/).map(function(s){return s.trim()}).filter(Boolean);if(!choices.length)throw Error("Add some choices");r.textContent=choices[Math.floor(Math.random()*choices.length)]}
if(a==="pass"){var n=Math.max(8,Math.min(128,Number(v("qtLen"))||20)),chars="ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789!@#$%&*";var bytes=new Uint32Array(n);crypto.getRandomValues(bytes);r.textContent=Array.from(bytes,function(b){return chars[b%chars.length]}).join("")}
if(a==="datediff"){var d1=new Date(v("qtDateA")+"T00:00:00"),d2=new Date(v("qtDateB")+"T00:00:00");if(isNaN(d1)||isNaN(d2))throw Error("Choose valid dates");r.textContent=Math.round((d2-d1)/86400000)+" days"}
if(a==="convert"){var n=Number(v("qtVal")),u=v("qtUnit");if(!Number.isFinite(n))throw Error("Enter a number");r.textContent=u==="length"?n+" m = "+(n*3.28084).toFixed(3)+" ft":u==="weight"?n+" kg = "+(n*2.20462).toFixed(3)+" lb":n+" °C = "+(n*9/5+32).toFixed(2)+" °F"}
if(a==="color")r.textContent=v("qtColor");
if(a==="count"){var d=new Date(v("qtTarget")+"T00:00:00");if(isNaN(d))throw Error("Choose a valid date");r.textContent=Math.ceil((d-new Date(new Date().toDateString()))/86400000)+" days"}
if(a==="dice")r.textContent="You rolled "+(1+Math.floor(Math.random()*6));
if(a==="coin")r.textContent=Math.random()<.5?"Heads":"Tails";
}catch(e){r.textContent="Error: "+e.message}
}
root.addEventListener("click",function(e){var b=e.target.closest("[data-qt],[data-run]");if(!b)return;if(b.dataset.qt){show(b.dataset.qt);return}var a=b.dataset.run;if(a==="start"){if(tick){clearInterval(tick);tick=null}else{tick=setInterval(function(){seconds=Math.max(0,seconds-1);var c=document.getElementById("qtClock");if(c)c.textContent=String(Math.floor(seconds/60)).padStart(2,"0")+":"+String(seconds%60).padStart(2,"0");if(!seconds){clearInterval(tick);tick=null}},1000)}return}if(a==="reset"){if(tick)clearInterval(tick);tick=null;seconds=1500;var c=document.getElementById("qtClock");if(c)c.textContent="25:00";return}run(a)});
document.getElementById("quickToolsOpen").addEventListener("click",function(){root.classList.add("open");root.setAttribute("aria-hidden","false");home.hidden=false;work.hidden=true});
document.getElementById("quickToolsClose").addEventListener("click",function(){root.classList.remove("open");root.setAttribute("aria-hidden","true");if(tick){clearInterval(tick);tick=null}});
root.addEventListener("click",function(e){if(e.target===root){root.classList.remove("open");root.setAttribute("aria-hidden","true")}});
document.addEventListener("keydown",function(e){if(e.key==="Escape")root.classList.remove("open")});
})();
</script>
"""
    html = html.replace("</body>", block + "\\n</body>", 1)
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
    if current_version not in {"3.3.0", "3.3.1", "3.4.0", "3.5.0", "3.6.0", "3.7.0", VERSION}:
        raise ValueError(f"Expected app version 3.3.0 or {VERSION}, found {current_version!r}")
    config["version"] = VERSION
    patched_html = upgrade_html(patched_html)
    patched_html = upgrade_orion_dashboard(patched_html)
    patched_html = upgrade_private_updater(patched_html)
    patched_html = upgrade_quick_tools(patched_html)
    config_bytes = json.dumps(config, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if str(manifest.get("version", "")) not in {"3.3.0", "3.3.1", "3.4.0", "3.5.0", "3.6.0", VERSION}:
        raise ValueError(f"Expected update.json version 3.3.0 or {VERSION}, found {manifest.get('version')!r}")
    notes = str(manifest.get("notes", manifest.get("changelog", ""))).strip()
    release_notes = [
        "• Top bar: restored desktop utilities, including App Hub, update and backup controls",
        "• Command palette (Ctrl+K): search notes and launch tools from one place",
        "• Templates: meeting, journal, project plan, task list and idea",
        "• Tags: add comma-separated tags and include them in note search",
        "• Note tools: safe duplicate and individual Markdown export",
        "• Writing statistics and clearer local auto-save status",
        "• Orion Control Centre: redesigned fleet overview and station browser",
        "• Player lookup and consolidated role management",
        "• Station tools grouped into one navigation area",
        "• Private GitHub updater: fine-grained read-only token held in memory for this session only",
        "• Live fleet player counts refresh automatically every 15 seconds",
        "• Quick Tools: calculator, focus timer, text toolkit, JSON formatter, scratchpad, random picker, password generator, date and unit converters, colour picker, countdown and dice"
    ]
    for release_note in release_notes:
        if release_note not in notes:
            notes = (notes + "\n" if notes else "") + release_note
    manifest["version"] = VERSION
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
    if b"RTXFJP_QUICKTOOLS_380" not in checked["resources/index.html"]:
        raise ValueError("Quick Tools did not survive archive rebuild")
    if b"RTXFJP_PRIVATE_UPDATER_360" not in checked["resources/index.html"]:
        raise ValueError("Private GitHub updater did not survive archive rebuild")
    if b"RTXFJP_LIVE_FLEET_REFRESH_371" not in checked["resources/index.html"]:
        raise ValueError("Automatic live fleet refresh did not survive archive rebuild")
    if b"const players=online.reduce" not in checked["resources/index.html"]:
        raise ValueError("Online player count calculation did not survive archive rebuild")
    if b"odcPlayerLookup" not in checked["resources/index.html"]:
        raise ValueError("Player lookup section ID fix did not survive archive rebuild")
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
