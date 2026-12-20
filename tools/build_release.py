#!/usr/bin/env python3
"""Build the 3.4.0 personal productivity upgrade for RTXFjp Utilities."""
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
VERSION = "3.4.0"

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
    if current_version not in {"3.3.0", "3.3.1", VERSION}:
        raise ValueError(f"Expected app version 3.3.0 or {VERSION}, found {current_version!r}")
    config["version"] = VERSION
    patched_html = upgrade_html(patched_html)
    config_bytes = json.dumps(config, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if str(manifest.get("version", "")) not in {"3.3.0", "3.3.1", VERSION}:
        raise ValueError(f"Expected update.json version 3.3.0 or {VERSION}, found {manifest.get('version')!r}")
    notes = str(manifest.get("notes", manifest.get("changelog", ""))).strip()
    release_notes = [
        "• Top bar: restored desktop utilities, including App Hub, update and backup controls",
        "• Command palette (Ctrl+K): search notes and launch tools from one place",
        "• Templates: meeting, journal, project plan, task list and idea",
        "• Tags: add comma-separated tags and include them in note search",
        "• Note tools: safe duplicate and individual Markdown export",
        "• Writing statistics and clearer local auto-save status"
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
