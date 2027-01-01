[Setup]
AppName=AGM
AppVersion=0.8.2
AppId=AGM-local-memory
DisableDirPage=no
DisableProgramGroupPage=yes
SetupLogging=yes
DefaultDirName={localappdata}\Programs\AGM
DefaultGroupName=AGM
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=AGM-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=yes

[Tasks]
; Unchecked: Windows "Controlled folder access" can block unsigned installers from writing to Desktop.
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Files]
Source: "..\dist\AGM\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{group}\AGM"; Filename: "{app}\AGM.exe"
Name: "{userdesktop}\AGM"; Filename: "{app}\AGM.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\AGM.exe"; Description: "Open AGM"; Flags: postinstall nowait skipifsilent

[Code]
// A copy started by an agent has no window and keeps files locked; stop it before copying.
function PrepareToInstall(var NeedsRestart: Boolean): String;
var Code: Integer;
begin
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /IM AGM.exe', '', SW_HIDE, ewWaitUntilTerminated, Code);
  Result := '';
end;
