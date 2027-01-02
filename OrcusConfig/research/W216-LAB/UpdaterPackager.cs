using System;
using System.Collections.Generic;
using System.IO;
using XviCrypto;
using ZIP;

// Offline helper around the 1.10 updater's own payload-packaging methods.
// It never opens the updater UI or touches a HID device.
internal static class UpdaterPackager
{
    private static int Main(string[] args)
    {
        try
        {
            if (args.Length == 1 && args[0] == "--version")
            {
                Console.WriteLine("UpdaterPackager for FirmwareUpdate 5.0.0.9");
                return 0;
            }
            if (args.Length >= 3 && args[0] == "extract")
            {
                bool ok = XviProtect.TryExtractHostPayload(args[1], args[2]);
                Console.WriteLine("extract=" + ok.ToString().ToLowerInvariant());
                return ok ? 0 : 2;
            }
            if (args.Length >= 7 && args[0] == "pack")
            {
                return Pack(args);
            }
            Console.Error.WriteLine("usage:");
            Console.Error.WriteLine("  extract <updater.exe> <dest-dir>");
            Console.Error.WriteLine("  pack <stage-dir> <model> <firmware-version> <host-blob-out> <config-name> <hex> [<hex> ...]");
            return 2;
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine(ex.ToString());
            return 1;
        }
    }

    private static int Pack(string[] args)
    {
        string stage = Path.GetFullPath(args[1]);
        string model = args[2];
        string firmwareVersion = args[3];
        string blobOut = Path.GetFullPath(args[4]);
        string config = Path.Combine(stage, args[5]);
        List<string> sourceFiles = new List<string>();
        sourceFiles.Add(config);
        for (int i = 6; i < args.Length; i++)
        {
            sourceFiles.Add(Path.Combine(stage, args[i]));
        }
        string logo = Path.Combine(stage, "logo.ico");
        if (File.Exists(logo))
        {
            sourceFiles.Add(logo);
        }

        List<string> zipFiles;
        string password = XviProtect.PrepareZipInputs(
            stage, sourceFiles, model, firmwareVersion, out zipFiles);
        string zipPath = Path.Combine(stage, "XVI.zip");
        ZipHelper zip = new ZipHelper();
        if (!zip.ZipManyFilesOrDictorys(zipFiles, zipPath, password))
        {
            throw new InvalidOperationException("official ZipHelper refused the package");
        }
        XviProtect.SealZip(zipPath);
        XviProtect.CleanupStage(stage);

        XviProtect.PackageMeta meta;
        if (!XviProtect.TryLoadMeta(stage, out meta))
        {
            throw new InvalidOperationException("new XVI.meta could not be reloaded");
        }
        byte[] salt = HexBytes(meta.SaltHex);
        string[] hostNames = new string[]
        {
            "HidSharp.dll",
            "ICSharpCode.SharpZipLib.dll",
            "INIFileParser.dll",
            "SmoothProgressBar.dll",
            "XVI.meta",
            "XVI.zip"
        };
        List<KeyValuePair<string, byte[]>> hostFiles =
            new List<KeyValuePair<string, byte[]>>();
        foreach (string name in hostNames)
        {
            string path = Path.Combine(stage, name);
            if (!File.Exists(path))
            {
                throw new FileNotFoundException("host payload input missing", path);
            }
            hostFiles.Add(new KeyValuePair<string, byte[]>(
                name, File.ReadAllBytes(path)));
        }
        byte[] blob = XviProtect.BuildHostBlob(hostFiles, salt, meta.SaltHex);
        File.WriteAllBytes(blobOut, blob);
        Console.WriteLine("salt=" + meta.SaltHex);
        Console.WriteLine("zip_password=" + password);
        Console.WriteLine("model=" + meta.Model);
        Console.WriteLine("fw=" + meta.Fw);
        Console.WriteLine("files=" + meta.Files);
        Console.WriteLine("host_blob_bytes=" + blob.Length);
        return 0;
    }

    private static byte[] HexBytes(string text)
    {
        if (text == null || text.Length % 2 != 0)
        {
            throw new ArgumentException("invalid salt hex");
        }
        byte[] result = new byte[text.Length / 2];
        for (int i = 0; i < result.Length; i++)
        {
            result[i] = Convert.ToByte(text.Substring(i * 2, 2), 16);
        }
        return result;
    }
}
