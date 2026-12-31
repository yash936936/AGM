[Setup]
AppName=AGM
AppVersion=0.8.0
DefaultDirName={localappdata}\Programs\AGM
DefaultGroupName=AGM
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=AGM-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=yes

[Files]
Source: "..\dist\AGM\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{group}\AGM"; Filename: "{app}\AGM.exe"
Name: "{userdesktop}\AGM"; Filename: "{app}\AGM.exe"

[Run]
Filename: "{app}\AGM.exe"; Description: "Open AGM"; Flags: postinstall nowait skipifsilent
