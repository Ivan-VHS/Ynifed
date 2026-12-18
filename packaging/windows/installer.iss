#define ProductName "Ynifed Workbench"
#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#ifndef OutputDir
  #define OutputDir "dist\\installer"
#endif
#ifndef AppSourceDir
  #define AppSourceDir "package"
#endif
#ifndef MainExecutable
  #define MainExecutable "Ynifed-Workbench.exe"
#endif

[Setup]
AppId={{E3B6D118-4C29-4A8A-8E6F-CE3F9B8AA106}}
AppName={#ProductName}
AppVersion={#AppVersion}
AppPublisher=Ivan-VHS
DefaultDirName={localappdata}\Programs\Ivan-VHS\{#ProductName}
DefaultGroupName={#ProductName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\..\dist\installer
OutputBaseFilename={#ProductName}-Setup-{#AppVersion}-windows-x64
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\{#MainExecutable}
CloseApplications=yes
RestartApplications=no

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "{#AppSourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#ProductName}"; Filename: "{app}\{#MainExecutable}"
Name: "{autodesktop}\{#ProductName}"; Filename: "{app}\{#MainExecutable}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MainExecutable}"; Description: "Launch {#ProductName}"; Flags: postinstall nowait skipifsilent unchecked
