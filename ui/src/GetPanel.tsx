const release = "https://github.com/yash936936/AGM/releases/latest";

export default function GetPanel() {
  return <div className="module-stack get-panel">
    <div className="token-card">
      <h2>Install AGM on Windows</h2>
      <p><a className="primary-button get-link" href={`${release}/download/AGM-Setup.exe`}>Download installer</a></p>
      <ol>
        <li>Run the installer. It is not code-signed, so Windows may warn you. If you trust the download, choose More info, then Run anyway.</li>
        <li>Open AGM, press Connect on the Setup page, then quit your AI app fully and reopen it.</li>
      </ol>
      <p>Installer fails? <a href={release}>Download AGM-portable.zip</a> instead, extract all of it, and run AGM.exe. No installation needed.</p>
    </div>
    <div className="token-card">
      <h2>Help</h2>
      <p><strong>“Access is denied” on start:</strong> install version 0.8.2 or newer, which picks another data folder automatically.</p>
      <p><strong>Installer cannot create a folder:</strong> end AGM.exe in Task Manager, then run the installer again and pick another folder. Still failing: send the “Setup Log” file from your %TEMP% folder with a GitHub issue.</p>
      <p><strong>A saved fact is not found:</strong> ask with the name and field, such as “Atlas deadline”.</p>
      <p><a href="https://github.com/yash936936/AGM#readme">macOS, Linux and manual setup</a> · <a href="https://github.com/yash936936/AGM/issues">Report a problem</a></p>
    </div>
  </div>;
}
