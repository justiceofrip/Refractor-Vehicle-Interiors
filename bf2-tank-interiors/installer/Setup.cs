// Tank Interiors for BF2 VR: a one-file installer. Puts the interiors into the game itself, so the normal BF2 VR shortcut has them.
// Adds its own archives to mods\bf2 (and mods\xpack, and DZB2's folder whatever it is called) plus one line in each archive list. No stock archive is changed.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Reflection;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Windows.Forms;
using Microsoft.Win32;
[assembly: AssemblyTitle("Tank Interiors for BF2 VR")]
[assembly: AssemblyProduct("Tank Interiors for BF2 VR")]
[assembly: AssemblyVersion("0.3.8.0")]

class Stop : Exception { public Stop(string m) : base(m) { } }

static class Mod {
    const string Marker = "TankInteriors_installed.txt";
    static readonly Encoding Latin = Encoding.GetEncoding(28591);

    public static string Find() {
        var tries = new List<string> { AppDomain.CurrentDomain.BaseDirectory };
        foreach (var key in new[] { @"SOFTWARE\Electronic Arts\EA Games\Battlefield 2", @"SOFTWARE\EA GAMES\Battlefield 2" })
            foreach (var view in new[] { RegistryView.Registry32, RegistryView.Registry64 })
                try {
                    using (var hive = RegistryKey.OpenBaseKey(RegistryHive.LocalMachine, view)) using (var k = hive.OpenSubKey(key))
                        if (k != null) tries.Add(Convert.ToString(k.GetValue("InstallDir")));
                } catch (Exception) { }
        foreach (var t in tries) if (!string.IsNullOrEmpty(t) && IsGame(t)) return Clean(t);
        return "";
    }
    public static string Clean(string p) { return Path.GetFullPath(p.Trim().Trim('"')).TrimEnd('\\', '/'); }
    static string In(string g, string mod, string file) { return Path.Combine(g, "mods", mod, file); }
    public static bool IsGame(string p) {
        try { return File.Exists(Path.Combine(p, "BF2.exe")) && (HasBf2(p) || HasDzb2(p)); } catch (Exception) { return false; }
    }
    public static bool HasVr(string g) { return File.Exists(Path.Combine(g, "BF2-VR.exe")); }
    public static bool HasSf(string g) { return File.Exists(In(g, "xpack", "ClientArchives.con")) && File.Exists(In(g, "xpack", "ServerArchives.con")); }
    public static bool HasBf2(string g) { return File.Exists(In(g, "bf2", "ClientArchives.con")) && File.Exists(In(g, "bf2", "ServerArchives.con")) && File.Exists(In(g, "bf2", "Objects_client.zip")); }
    // DZB2 by its name or by its own shader archive, so a renamed or versioned folder is found too, and a copy of the game that holds only DZB2.
    public static List<string> Dzb2(string g) {
        var found = new List<string>(); var mods = Path.Combine(g, "mods"); if (!Directory.Exists(mods)) return found;
        foreach (var d in Directory.GetDirectories(mods)) {
            var n = Path.GetFileName(d); if (Same(n, "bf2") || Same(n, "xpack") || !File.Exists(In(g, n, "ClientArchives.con")) || !File.Exists(In(g, n, "ServerArchives.con"))) continue;
            if (n.IndexOf("dzb2", StringComparison.OrdinalIgnoreCase) >= 0 || File.ReadAllText(In(g, n, "ClientArchives.con"), Latin).IndexOf("Shaders_client_dzb2.zip", StringComparison.OrdinalIgnoreCase) >= 0) found.Add(n);
        }
        return found;
    }
    static bool Same(string a, string b) { return string.Equals(a, b, StringComparison.OrdinalIgnoreCase); }
    public static bool HasDzb2(string g) { return Dzb2(g).Count > 0; }
    static string Home(string g) { return HasBf2(g) || !HasDzb2(g) ? "bf2" : Dzb2(g)[0]; }
    public static bool Installed(string g) { return File.Exists(In(g, Home(g), Marker)); }
    public static bool CanWrite(string g) {
        try { var t = In(g, Home(g), "ti_" + Guid.NewGuid().ToString("N") + ".tmp"); File.WriteAllText(t, ""); File.Delete(t); return true; } catch (UnauthorizedAccessException) { return false; }
    }
    static void Check(string g) {
        if (!IsGame(g)) throw new Stop("That folder is not a Battlefield 2 1.5 installation. Choose the folder that has BF2.exe in it.");
        if (Process.GetProcessesByName("BF2").Length + Process.GetProcessesByName("BF2-VR").Length > 0) throw new Stop("Battlefield 2 is running. Close it and try again.");
    }

    public static void Install(string g, bool lean, Action<string> say) {
        g = Clean(g); Check(g); say("Installing...");
        var marker = In(g, Home(g), Marker); bool changed = File.Exists(marker) && File.ReadAllText(marker).Contains("lock=changed"); changed |= lean && SetLock(g, "1", "0");
        // The marker goes in first, so a half-finished install can always be repaired or removed.
        File.WriteAllText(marker, "Tank Interiors for BF2 VR 0.3.8. Use its installer to remove it.\r\n" + (changed ? "lock=changed\r\n" : ""));
        // Files before the lines that load them; no stock archive is touched.
        var done = new List<string>();
        if (HasBf2(g)) {
            foreach (var k in new[] { "client", "server" }) Unpack("TankInteriors_" + k + ".zip", In(g, "bf2", "TankInteriors_" + k + ".zip"));
            Lines(In(g, "bf2", "ClientArchives.con"), "TankInteriors_client.zip"); Lines(In(g, "bf2", "ServerArchives.con"), "TankInteriors_server.zip");
            done.Add("Battlefield 2");
        }
        if (HasBf2(g) && HasSf(g)) {
            foreach (var k in new[] { "client", "server" }) Unpack("TankInteriorsSF_" + k + ".zip", In(g, "xpack", "TankInteriorsSF_" + k + ".zip"));
            Lines(In(g, "xpack", "ClientArchives.con"), "TankInteriorsSF_client.zip", "mods/bf2/TankInteriors_client.zip"); Lines(In(g, "xpack", "ServerArchives.con"), "TankInteriorsSF_server.zip", "mods/bf2/TankInteriors_server.zip"); done.Add("Special Forces");
        }
        // DZB2 has its own tanks, so it gets its own archives; its files stay as they are.
        foreach (var dz in Dzb2(g)) {
            foreach (var k in new[] { "client", "server" }) Unpack("TankInteriorsDZB2_" + k + ".zip", In(g, dz, "TankInteriorsDZB2_" + k + ".zip"));
            Lines(In(g, dz, "ClientArchives.con"), "TankInteriorsDZB2_client.zip"); Lines(In(g, dz, "ServerArchives.con"), "TankInteriorsDZB2_server.zip"); done.Add("DZB2 (mods\\" + dz + ")");
        }
        say("Installed for " + string.Join(", ", done) + "." + (HasDzb2(g) ? "" : " DZB2 is not in this Battlefield 2 folder. If you play it, choose the BF2.exe that DZB2 runs from."));
    }

    public static void Uninstall(string g, Action<string> say) {
        g = Clean(g); Check(g); var marker = In(g, Home(g), Marker); if (!File.Exists(marker)) { say("Tank Interiors is not installed there."); return; }
        say("Removing..."); if (File.ReadAllText(marker).Contains("lock=changed")) SetLock(g, "0", "1");
        var places = new List<string> { "bf2", "xpack" }; places.AddRange(Dzb2(g));
        foreach (var m in places) {
            foreach (var k in new[] { "Client", "Server" }) { var c = In(g, m, k + "Archives.con"); if (File.Exists(c)) Lines(c); }
            if (Directory.Exists(Path.Combine(g, "mods", m))) foreach (var k in new[] { "client", "server" }) File.Delete(In(g, m, (m == "bf2" ? "TankInteriors_" : m == "xpack" ? "TankInteriorsSF_" : "TankInteriorsDZB2_") + k + ".zip"));
        }
        File.Delete(marker); say("Removed. The game's own files are as they were.");
    }

    // Our archives load first, so their vehicles win. Taking the lines out again gives back the file exactly as it was.
    static void Lines(string con, params string[] archives) {
        var old = File.ReadAllText(con, Latin); var t = Regex.Replace(old, @"(?im)^fileManager\.mountArchive (?:mods/bf2/)?TankInteriors(?:SF|DZB2)?_(?:client|server)\.zip Objects\r?\n", "");
        var nl = t.Contains("\r\n") || !t.Contains("\n") ? "\r\n" : "\n"; var add = new StringBuilder(); foreach (var a in archives) add.Append("fileManager.mountArchive " + a + " Objects" + nl);
        t = add + t; if (t == old) return;
        if ((File.GetAttributes(con) & FileAttributes.ReadOnly) != 0) File.SetAttributes(con, FileAttributes.Normal);
        var temp = con + ".ti_new"; File.WriteAllText(temp, t, Latin); File.Delete(con); File.Move(temp, con);
    }
    static void Unpack(string resource, string path) {
        using (var s = Assembly.GetExecutingAssembly().GetManifestResourceStream(resource)) {
            if (s == null) throw new Stop("This copy of the installer is incomplete. Download it again.");
            using (var f = File.Create(path)) s.CopyTo(f);
        }
    }
    // The VR mod's own option: "Lock position in gunner seat".
    static bool SetLock(string g, string from, string to) {
        var ini = Path.Combine(g, "vr_stereo.ini"); if (!File.Exists(ini)) return false;
        var t = File.ReadAllText(ini, Latin); var n = Regex.Replace(t, @"(?m)^(gunner_position_lock=)" + from + @"(?=\s*$)", "${1}" + to); if (n == t) return false;
        File.WriteAllText(ini, n, Latin); return true;
    }
}

class Window : Form {
    readonly TextBox path = new TextBox(); readonly CheckBox lean = new CheckBox(); readonly Button install = new Button(), remove = new Button(), browse = new Button(); readonly Label status = new Label();
    public Window(string start) {
        Text = "Tank Interiors for BF2 VR"; Font = new Font("Segoe UI", 9.75f); AutoScaleMode = AutoScaleMode.Dpi; AutoScaleDimensions = new SizeF(96, 96); ClientSize = new Size(560, 240); FormBorderStyle = FormBorderStyle.FixedDialog; MaximizeBox = false; StartPosition = FormStartPosition.CenterScreen;
        Put(new Label { Text = "Battlefield 2 folder (the one with BF2.exe in it):" }, 16, 16, 528, 22);
        Put(path, 16, 42, 430, 26); browse.Text = "Browse..."; Put(browse, 454, 41, 90, 28);
        lean.Text = "Let me lean back from the periscope (turns off the VR seat lock)"; lean.Checked = true; Put(lean, 16, 82, 528, 26);
        install.Text = "Install"; Put(install, 16, 124, 150, 36); remove.Text = "Uninstall"; Put(remove, 176, 124, 120, 36); Put(status, 16, 176, 528, 56);
        path.Text = start.Length > 0 ? start : Mod.Find(); path.TextChanged += (s, e) => Look(); Look();
        browse.Click += (s, e) => { using (var d = new OpenFileDialog { Title = "Choose BF2.exe in your Battlefield 2 folder", Filter = "Battlefield 2|BF2.exe" }) if (d.ShowDialog(this) == DialogResult.OK) path.Text = Path.GetDirectoryName(d.FileName); };
        install.Click += (s, e) => Run(false); remove.Click += (s, e) => Run(true); AcceptButton = install;
    }
    void Put(Control c, int x, int y, int w, int h) { c.SetBounds(x, y, w, h); Controls.Add(c); }
    void Look() {
        var g = path.Text.Trim(); var ok = g.Length > 0 && Mod.IsGame(g); install.Enabled = ok; remove.Enabled = ok && Mod.Installed(g); install.Text = remove.Enabled ? "Update / Repair" : "Install";
        status.Text = !ok ? "Choose the folder that has BF2.exe in it." : !Mod.HasVr(g) ? "BF2-VR is not in this folder. The interiors still install, for normal desktop play." : "Found: BF2-VR" + (Mod.HasSf(g) ? ", Special Forces" : "") + (Mod.HasDzb2(g) ? ", DZB2 (mods\\" + string.Join(", ", Mod.Dzb2(g)) + ")" : ". DZB2 is not in this folder") + ".";
    }
    void Run(bool off) {
        var g = path.Text; bool l = lean.Checked;
        try { if (!Mod.CanWrite(Mod.Clean(g))) { Process.Start(new ProcessStartInfo(Application.ExecutablePath, "--folder \"" + Mod.Clean(g) + "\"") { UseShellExecute = true, Verb = "runas" }); Close(); return; } }
        catch (Exception x) { status.Text = "This folder needs administrator rights. " + x.Message; return; }
        foreach (Control c in Controls) if (!(c is Label)) c.Enabled = false;
        new Thread(() => {
            string end; Action<string> say = m => BeginInvoke((Action)(() => status.Text = m));
            try { string last = ""; Action<string> both = m => { last = m; say(m); }; if (off) Mod.Uninstall(g, both); else Mod.Install(g, l, both); end = last; }
            catch (Exception x) { end = "Stopped: " + x.Message; }
            BeginInvoke((Action)(() => { foreach (Control c in Controls) c.Enabled = true; Look(); status.Text = end; }));
        }) { IsBackground = false }.Start();
    }
}

static class Program {
    [STAThread]
    static int Main(string[] a) {
        if (a.Length >= 2 && (a[0] == "--install" || a[0] == "--uninstall")) { // --install FOLDER [--lean]
            var log = new StringBuilder(); int code = 0;
            try { if (a[0] == "--install") Mod.Install(a[1], Array.IndexOf(a, "--lean") > 0, m => log.AppendLine(m)); else Mod.Uninstall(a[1], m => log.AppendLine(m)); }
            catch (Exception x) { log.AppendLine("Stopped: " + x.Message); code = 1; }
            Console.Write(log); return code;
        }
        Application.EnableVisualStyles(); Application.SetCompatibleTextRenderingDefault(false); Application.Run(new Window(a.Length == 2 && a[0] == "--folder" ? a[1] : "")); return 0;
    }
}
