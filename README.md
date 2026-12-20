MY NOTES - Windows app (v1.1.0)
================================

TO USE IT
1. Unzip this folder somewhere you can write to (Documents or Desktop is fine,
   NOT Program Files).
2. Double-click "My Notes.exe".
   - If Windows says "Windows protected your PC", click More info, then Run anyway.
     (It says this because the app isn't code-signed, which costs money.)
   - It needs Microsoft WebView2, which is already built in to Windows 11 and
     up-to-date Windows 10. If the window never appears, install it free from
     Microsoft: search "WebView2 Runtime".
3. Right-click the exe, Send to, Desktop (create shortcut) if you want a shortcut.

Your notes save automatically. Use Export backup in the sidebar now and then.

UPDATES (automatic from your GitHub)
- The app is locked to the repo: fjpee/my-notes
- Open the app: it quietly checks a few seconds after launch.
- Or click "Check for updates" in the sidebar.
- When an update is available you will see the version number and the full
  changelog ("What's new"). Click Download, then Restart & install.

TO PUBLISH AN UPDATE
1. Upload the two files from the "for-GitHub" folder (update.json and resources.neu)
   to the root of https://github.com/fjpee/my-notes (replace the old ones).
2. Commit to the main branch.
3. Open the app (or press Check for updates).

QUICK LAUNCH
- Sidebar button "Quick Launch" (desktop only).
- Comes with Notepad, Calculator, File Explorer, and Command Prompt.
- Add your own: name + full path or command (e.g. C:\Games\game.exe).

IF AN UPDATE EVER GOES WRONG
Close the app, then in this folder delete resources.neu and rename resources.neu.bak
to resources.neu. That puts the previous version back.
