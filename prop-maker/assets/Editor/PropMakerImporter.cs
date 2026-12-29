#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;

namespace PropMaker.Editor
{
    // Put this file in an Editor folder. Nothing runs automatically on project load.
    public static class PropMakerImporter
    {
        const string Parent = "Assets/PropMaker";
        static readonly string[] Maps = { "BaseColor", "Normal", "Mask", "ORM" };

#pragma warning disable CS0649 // Assigned by JsonUtility.
        [Serializable] class Manifest { public int format; public string slug; public Atlas[] atlases; public Asset[] assets; public Cluster[] clusters; }
        [Serializable] class Atlas { public string id; public int size; }
        [Serializable] class Asset { public string id, family, mount; public float[] size; }
        [Serializable] class Cluster { public string id; public Item[] items; }
        [Serializable] class Item { public string id; public float[] p; public float yaw, scale; }
#pragma warning restore CS0649

        [MenuItem("Tools/Prop Maker/Import Folder...")]
        static void ChooseFolder()
        {
            var folder = EditorUtility.OpenFolderPanel("Prop Maker — Manifest.json", "", "");
            if (string.IsNullOrEmpty(folder)) return;
            try { Selection.activeObject = AssetDatabase.LoadAssetAtPath<DefaultAsset>(Import(folder)); }
            catch (Exception e) { Debug.LogException(e); EditorUtility.DisplayDialog("Prop Maker", e.Message, "OK"); }
        }

        static void Require(bool ok, string message)
        {
            if (!ok) throw new InvalidDataException(message);
        }

        static bool ValidId(string id, bool slug = false) =>
            id != null && Regex.IsMatch(id, slug ? @"\A[a-z][a-z0-9-]*\z" : @"\A[A-Za-z][A-Za-z0-9_]*\z") &&
            !Regex.IsMatch(id, @"\A(?i:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])\z");

        static bool Finite(float value) => !float.IsNaN(value) && !float.IsInfinity(value);
        static bool Triple(float[] values) => values != null && values.Length == 3 && values.All(Finite);
        static Vector3 Vector(float[] a) => new Vector3(a[0], a[1], a[2]);
        static string TexturePath(string id, string kind) => $"Textures/{id}_{kind}.png";

        static void CheckPng(string path, int size, bool alpha)
        {
            using var file = File.OpenRead(path);
            using var reader = new BinaryReader(file);
            int Dimension() => reader.ReadByte() << 24 | reader.ReadByte() << 16 | reader.ReadByte() << 8 | reader.ReadByte();
            Require(reader.ReadUInt64() == 0x0a1a0a0d474e5089UL && Dimension() == 13 &&
                    reader.ReadUInt32() == 0x52444849 && Dimension() == size && Dimension() == size &&
                    reader.ReadByte() == 8 && reader.ReadByte() == (alpha ? 6 : 2),
                    $"Expected {size} × {size} 8-bit {(alpha ? "RGBA" : "RGB")} PNG: {path}");
        }

        static Manifest Validate(string folder)
        {
            var json = File.ReadAllText(Path.Combine(folder, "Manifest.json"), new UTF8Encoding(false, true));
            var data = JsonUtility.FromJson<Manifest>(json);
            Require(data != null && data.format == 1 && ValidId(data.slug, true), "Invalid format or slug in Manifest.json");
            Require(data.atlases?.Length > 0 && data.assets?.Length > 0 && data.clusters != null, "Missing atlases, assets or clusters");
            var ids = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            foreach (var a in data.atlases)
            {
                Require(ValidId(a?.id) && ids.Add(a.id) && a.size > 0 && Mathf.IsPowerOfTwo(a.size), $"Invalid or duplicate atlas: {a?.id}");
                foreach (var kind in Maps) CheckPng(Path.Combine(folder, TexturePath(a.id, kind)), a.size, kind == "Mask");
            }
            ids.Clear();
            foreach (var a in data.assets)
            {
                Require(ValidId(a?.id) && ids.Add(a.id) && data.atlases.Any(t => t.id == a.family) &&
                        Triple(a.size) && a.size.All(v => v >= 0) && a.size.Any(v => v > 0), $"Invalid or duplicate asset: {a?.id}");
                Require(a.mount == "ground" || a.mount == "wall" || a.mount == "ceiling", $"Unknown mount: {a.id}");
                var path = Path.Combine(folder, "Models", a.id + ".fbx");
                Require(File.Exists(path) && new FileInfo(path).Length > 0, $"Missing FBX: {path}");
            }
            ids.Clear();
            foreach (var c in data.clusters)
            {
                Require(ValidId(c?.id) && ids.Add(c.id) && c.items?.Length > 0, $"Invalid or duplicate layout: {c?.id}");
                foreach (var item in c.items)
                    Require(item != null && data.assets.Any(a => a.id == item.id) && Triple(item.p) && Finite(item.yaw) &&
                            Finite(item.scale) && item.scale > 0, $"Unknown model or invalid transform in {c.id}: {item?.id}");
            }
            return data;
        }

        static string Disk(string path) => Path.Combine(Path.GetDirectoryName(Application.dataPath), path);
        static bool Taken(string path) => File.Exists(Disk(path)) || Directory.Exists(Disk(path)) || File.Exists(Disk(path) + ".meta");
        static void NewFolder(string parent, string name)
        {
            var path = parent + "/" + name;
            Require(!Taken(path) && AssetDatabase.GUIDToAssetPath(AssetDatabase.CreateFolder(parent, name)) == path,
                    $"Cannot create folder: {path}");
        }

        static string Copy(string folder, string stage, string relative)
        {
            var path = stage + "/" + relative;
            Require(!Taken(path), $"Existing file: {path}");
            File.Copy(Path.Combine(folder, relative), Disk(path), false);
            AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceSynchronousImport);
            return path;
        }

        static Texture2D LoadMap(string folder, string stage, Atlas atlas, string kind)
        {
            string path = Copy(folder, stage, TexturePath(atlas.id, kind));
            var importer = AssetImporter.GetAtPath(path) as TextureImporter;
            Require(importer, $"Texture import failed: {path}");
            bool normal = kind == "Normal";
            importer.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
            importer.sRGBTexture = kind == "BaseColor";
            importer.convertToNormalmap = false;
            importer.flipGreenChannel = false;
            importer.alphaSource = kind == "Mask" ? TextureImporterAlphaSource.FromInput : TextureImporterAlphaSource.None;
            importer.alphaIsTransparency = false;
            importer.maxTextureSize = atlas.size;
            importer.mipmapEnabled = true;
            importer.wrapMode = TextureWrapMode.Clamp;
            importer.filterMode = FilterMode.Trilinear;
            importer.textureCompression = TextureImporterCompression.CompressedHQ;
            var desktop = importer.GetPlatformTextureSettings("Standalone");
            desktop.overridden = true;
            desktop.maxTextureSize = atlas.size;
            desktop.format = normal ? TextureImporterFormat.BC5 : TextureImporterFormat.BC7;
            importer.SetPlatformTextureSettings(desktop);
            importer.SaveAndReimport();
            var map = AssetDatabase.LoadAssetAtPath<Texture2D>(path);
            Require(map && map.width == atlas.size && map.height == atlas.size, $"Unexpected texture size: {path}");
            return map;
        }

        static Material MakeMaterial(string folder, string stage, Atlas atlas, Shader shader)
        {
            var color = LoadMap(folder, stage, atlas, "BaseColor");
            var normal = LoadMap(folder, stage, atlas, "Normal");
            var mask = LoadMap(folder, stage, atlas, "Mask");
            var name = "M_" + atlas.id;
            var path = $"{stage}/Materials/{name}.mat";
            Require(!Taken(path), $"Existing material: {path}");
            var mat = new Material(shader) { name = name, enableInstancing = true };
            mat.SetColor("_BaseColor", Color.white);
            mat.SetTexture("_BaseMap", color);
            mat.SetTexture("_BumpMap", normal);
            mat.SetTexture("_MetallicGlossMap", mask);
            mat.SetTexture("_OcclusionMap", mask);
            mat.SetFloat("_Smoothness", 1);
            mat.SetFloat("_OcclusionStrength", 1);
            mat.EnableKeyword("_NORMALMAP");
            mat.EnableKeyword("_METALLICSPECGLOSSMAP");
            mat.EnableKeyword("_OCCLUSIONMAP");
            AssetDatabase.CreateAsset(mat, path);
            Require(AssetDatabase.Contains(mat), $"Cannot save material: {name}");
            return mat;
        }

        static GameObject LoadModel(string folder, string stage, Asset asset, Material mat, Scene scene)
        {
            var path = Copy(folder, stage, $"Models/{asset.id}.fbx");
            var importer = AssetImporter.GetAtPath(path) as ModelImporter;
            Require(importer, $"Model import failed: {path}");
            importer.preserveHierarchy = true;
            importer.importAnimation = importer.importBlendShapes = importer.importCameras = importer.importLights = false;
            importer.animationType = ModelImporterAnimationType.None;
            importer.addCollider = false;
            importer.globalScale = 1;
            importer.useFileScale = true;
            importer.meshCompression = ModelImporterMeshCompression.Off;
            importer.importNormals = ModelImporterNormals.Import;
            importer.importTangents = ModelImporterTangents.CalculateMikk;
            importer.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
            importer.materialLocation = ModelImporterMaterialLocation.InPrefab;
            importer.materialName = ModelImporterMaterialName.BasedOnMaterialName;
            importer.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), mat.name), mat);
            importer.SaveAndReimport();
            var model = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            Require(model, $"Cannot load FBX: {path}");
            var instance = (GameObject)PrefabUtility.InstantiatePrefab(model, scene);
            try
            {
                var renderers = instance.GetComponentsInChildren<Renderer>(true);
                Require(renderers.Length > 0, $"No meshes: {asset.id}");
                var bounds = renderers[0].bounds;
                foreach (var renderer in renderers)
                {
                    var filter = renderer.GetComponent<MeshFilter>();
                    Require(renderer is MeshRenderer && filter && filter.sharedMesh && renderer.sharedMaterials.Length > 0 &&
                            renderer.sharedMaterials.All(m => m == mat), $"{asset.id}/{renderer.name}: expected rigid mesh using {mat.name}");
                    var mesh = filter.sharedMesh;
                    Require(mesh.HasVertexAttribute(VertexAttribute.TexCoord0) && mesh.HasVertexAttribute(VertexAttribute.Normal) &&
                            mesh.HasVertexAttribute(VertexAttribute.Tangent), $"Missing UVs, normals or tangents: {mesh.name}");
                    bounds.Encapsulate(renderer.bounds);
                }
                Require((bounds.size - Vector(asset.size)).magnitude < .003f, $"Wrong metre dimensions for {asset.id}: {bounds.size:F4}");
                float offset = asset.mount == "wall" ? bounds.max.z : asset.mount == "ceiling" ? bounds.max.y : bounds.min.y;
                Require(Mathf.Abs(offset) < .003f, $"Wrong {asset.mount} pivot for {asset.id}: {offset:F4} m");
            }
            finally { UnityEngine.Object.DestroyImmediate(instance); }
            return model;
        }

        static void Layout(string stage, Cluster layout, Dictionary<string, GameObject> models, Scene scene)
        {
            // Keep the active scene clean until the root belongs to the preview scene.
            var root = EditorUtility.CreateGameObjectWithHideFlags(layout.id, HideFlags.HideAndDontSave);
            var counts = new Dictionary<string, int>();
            try
            {
                SceneManager.MoveGameObjectToScene(root, scene);
                root.hideFlags = HideFlags.None;
                root.transform.hideFlags = HideFlags.None;
                foreach (var item in layout.items)
                {
                    var child = (GameObject)PrefabUtility.InstantiatePrefab(models[item.id], scene);
                    counts.TryGetValue(item.id, out int n);
                    counts[item.id] = ++n;
                    child.name = $"{item.id}_{n:D3}";
                    var t = child.transform;
                    t.SetParent(root.transform, false);
                    t.localPosition = Vector(item.p);
                    t.localRotation = Quaternion.Euler(0, item.yaw, 0);
                    t.localScale = Vector3.one * item.scale;
                    PrefabUtility.RecordPrefabInstancePropertyModifications(child);
                    PrefabUtility.RecordPrefabInstancePropertyModifications(t);
                }
                var path = $"{stage}/Layouts/{layout.id}.prefab";
                Require(!Taken(path) && PrefabUtility.SaveAsPrefabAsset(root, path), $"Cannot save layout: {path}");
            }
            finally { UnityEngine.Object.DestroyImmediate(root); }
        }

        public static string Import(string folder)
        {
            Require(!EditorApplication.isPlayingOrWillChangePlaymode, "Leave Play Mode before importing.");
            folder = Path.GetFullPath(folder);
            var manifest = Validate(folder);
            var shader = Shader.Find("Universal Render Pipeline/Lit");
            Require(shader, "Universal Render Pipeline/Lit is not available in this project.");
            if (!Taken(Parent)) NewFolder("Assets", "PropMaker");
            Require(AssetDatabase.IsValidFolder(Parent) && (File.GetAttributes(Disk(Parent)) & FileAttributes.ReparsePoint) == 0,
                    $"Expected a local folder: {Parent}");
            string output = Parent + "/" + manifest.slug;
            for (int i = 2; Taken(output); i++) output = $"{Parent}/{manifest.slug}-{i}";
            string pending = "import-" + Guid.NewGuid().ToString("N");
            NewFolder(Parent, pending);
            string stage = Parent + "/" + pending;
            try
            {
                foreach (var name in new[] { "Textures", "Materials", "Models", "Layouts" }) NewFolder(stage, name);
                var materials = manifest.atlases.ToDictionary(a => a.id, a => MakeMaterial(folder, stage, a, shader));
                var preview = EditorSceneManager.NewPreviewScene();
                try
                {
                    var models = manifest.assets.ToDictionary(a => a.id, a => LoadModel(folder, stage, a, materials[a.family], preview));
                    foreach (var c in manifest.clusters) Layout(stage, c, models, preview);
                }
                finally { EditorSceneManager.ClosePreviewScene(preview); }
                Require(!Taken(output), $"Destination already exists: {output}");
                string error = AssetDatabase.MoveAsset(stage, output);
                Require(string.IsNullOrEmpty(error), error);
                Debug.Log($"Prop Maker: {manifest.assets.Length} models, {manifest.clusters.Length} layouts in {output}");
                return output;
            }
            catch (Exception error)
            {
                throw new InvalidOperationException($"Import stopped. Partial output: {stage}\n{error.Message}", error);
            }
        }
    }
}
#endif
