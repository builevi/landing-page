using System;
using System.IO;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

// Editor-only art construction. Stage 1 deliberately contains no gameplay.
public static class BedroomStageBuilder
{
    const string Root = "Assets/Art/Bedroom";
    static Transform room, actor, props;
    static readonly Dictionary<string, Material> materials = new Dictionary<string, Material>();
    static Material cream, green, sage, wood, gold, dark, skin, pink, white, navy;
    static Vector3 V(float x,float y,float z) => new Vector3(x,y,z);
    static Material Mat(string name, string hex, float gloss=.15f, float glow=0)
    {
        string p=Root+"/"+name+".mat";
        var m=AssetDatabase.LoadAssetAtPath<Material>(p);
        if (!m) { m=new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(m,p); }
        ColorUtility.TryParseHtmlString(hex,out var c);
        m.color=c; m.SetFloat("_Smoothness",gloss);
        if(glow>0){m.EnableKeyword("_EMISSION");m.SetColor("_EmissionColor",c*glow);}
        materials[name]=m;return m;
    }
    static GameObject Shape(string n, PrimitiveType type, Vector3 pos, Vector3 scale, Material m, Transform parent=null)
    {
        var g=GameObject.CreatePrimitive(type);g.name=n;g.transform.SetParent(parent?parent:room,false);
        g.transform.localPosition=pos;g.transform.localScale=scale;g.GetComponent<Renderer>().sharedMaterial=m;
        UnityEngine.Object.DestroyImmediate(g.GetComponent<Collider>());return g;
    }
    static GameObject Box(string n,Vector3 p,Vector3 s,Material m,Transform t=null)=>Shape(n,PrimitiveType.Cube,p,s,m,t);
    static GameObject Ball(string n,Vector3 p,Vector3 s,Material m,Transform t=null)=>Shape(n,PrimitiveType.Sphere,p,s,m,t);
    static GameObject Rod(string n,Vector3 a,Vector3 b,float r,Material m,Transform t=null)
    {
        var g=Shape(n,PrimitiveType.Cylinder,(a+b)/2,V(r,(b-a).magnitude/2,r),m,t);
        g.transform.localRotation=Quaternion.FromToRotation(Vector3.up,b-a);return g;
    }
    static void Curve(string n,Vector3[] points,float radius,Material m,Transform t)
    {for(int i=1;i<points.Length;i++) Rod(n+i,points[i-1],points[i],radius,m,t);}
    static void Label(string n,string text,Vector3 p,float size,Color color,Transform parent)
    {
        var go=new GameObject(n);go.transform.SetParent(parent,false);go.transform.localPosition=p;
        var tm=go.AddComponent<TextMesh>();tm.text=text;tm.characterSize=size;tm.fontSize=80;
        tm.anchor=TextAnchor.MiddleCenter;tm.alignment=TextAlignment.Center;tm.color=color;
        tm.font=AssetDatabase.LoadAssetAtPath<Font>("Assets/Art/Fonts/NotoSans-Bold.ttf");
        go.GetComponent<MeshRenderer>().sharedMaterial=tm.font.material;
    }
    static void Plant(float x,float y,float z,float s)
    {
        var p=new GameObject("Sculpted foliage").transform;p.SetParent(room);p.localPosition=V(x,y,z);p.localScale=Vector3.one*s;
        Shape("Terracotta pot",PrimitiveType.Cylinder,V(0,.23f,0),V(.44f,.23f,.44f),Mat("Clay","#BC765B"),p);
        Shape("Pot rim",PrimitiveType.Cylinder,V(0,.45f,0),V(.49f,.045f,.49f),Mat("ClayRim","#DCAD86"),p);
        for(int i=0;i<7;i++){
            float a=i*2.399f;var end=V(Mathf.Cos(a)*.48f,.9f+(i%3)*.2f,Mathf.Sin(a)*.28f);
            Rod("Stem",V(0,.4f,0),end,.035f,green,p);
            var leaf=Ball("Leaf",end,V(.24f,.56f,.10f),i%2==0?sage:green,p);leaf.transform.localRotation=Quaternion.Euler(15,i*31,Mathf.Sin(a)*40);
        }
    }
    static void Bottle(float x,float z,float h,Material liquid,string name)
    {
        var p=new GameObject(name).transform;p.SetParent(props);p.position=V(x,1.49f,z);
        Shape("Bottle body",PrimitiveType.Cylinder,V(0,h*.45f,0),V(.21f,h*.45f,.21f),liquid,p);
        Shape("Cap",PrimitiveType.Cylinder,V(0,h*.94f,0),V(.17f,.06f,.17f),gold,p);
        Box("Cream label",V(0,h*.48f,-.107f),V(.16f,h*.38f,.012f),cream,p);
        Label("Placeholder label","alo",V(0,h*.48f,-.119f),.008f,new Color(.15f,.25f,.16f),p);
    }
    [MenuItem("Truong Alo/Build Stage 1 Bedroom")]
    public static void Build()
    {
        Directory.CreateDirectory(Root);AssetDatabase.Refresh();
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        room=new GameObject("01 · Bedroom set").transform;
        actor=new GameObject("02 · Truong Alo — original stylized character").transform;
        props=new GameObject("03 · Vanity props — generic placeholders").transform;
        cream=Mat("Linen","#F1E1BF");green=Mat("Forest","#254D3F");sage=Mat("Sage","#8AA890");
        wood=Mat("Warm oak","#A7734D");gold=Mat("Brass","#D6AD61",.6f);dark=Mat("Espresso","#2A252D");
        skin=Mat("Warm skin","#DDA27D");pink=Mat("Blush","#CA7B76");white=Mat("Ivory","#FFF2D6");navy=Mat("Midnight blue","#1A304D");
        var wall=Mat("Wall sage","#73917B");var floor=Mat("Floor oak","#B5906B");
        Box("Floor platform",V(0,-.18f,.5f),V(11,.3f,6),wood);
        for(int i=0;i<22;i++) Box("Oak floorboard",V(-5.25f+i*.5f,-.012f,.5f),V(.485f,.055f,5.9f),i%3==0?wood:floor);
        Box("Back wall",V(0,2.5f,3.25f),V(11,5,.18f),wall);
        Box("Left return wall",V(-5.45f,2.5f,.4f),V(.18f,5,5.7f),sage);
        Box("Skirting",V(0,.18f,3.08f),V(10.9f,.25f,.1f),cream);
        Box("Picture rail",V(0,4.68f,3.08f),V(10.9f,.10f,.1f),gold);
        for(int i=0;i<11;i++) Box("Wall panelling",V(-5+i,.85f,3.10f),V(.025f,1.4f,.03f),sage);
        // Window, moon and individually placed stars. All real 3D geometry.
        Box("Window frame",V(-3.72f,3.1f,3.02f),V(2.05f,2.55f,.18f),cream);
        Box("Night beyond window",V(-3.72f,3.1f,2.91f),V(1.84f,2.34f,.035f),navy);
        var moon=Mat("Moon glow","#FFF0BB",.1f,1.1f);
        Ball("Moon",V(-3.22f,3.75f,2.83f),V(.49f,.49f,.035f),moon);
        Ball("Moon crescent cutout",V(-3.10f,3.84f,2.79f),V(.43f,.43f,.04f),navy);
        for(int i=0;i<17;i++) {float x=-4.55f+(i*47%100)*.016f,y=2.1f+(i*37%100)*.02f;Ball("Starlight",V(x,y,2.84f),Vector3.one*(i%3==0?.035f:.02f),moon);}
        Box("Window mullion",V(-3.72f,3.1f,2.78f),V(.05f,2.4f,.04f),cream);
        Box("Window crossbar",V(-3.72f,2.95f,2.78f),V(1.9f,.05f,.04f),cream);
        for(int side=0;side<2;side++)for(int i=0;i<4;i++)
            Shape("Curtain fold",PrimitiveType.Capsule,V(-4.95f+side*2.47f+i*.10f,3.05f,2.6f),V(.22f,1.48f,.22f),cream);
        Rod("Curtain rail",V(-5.08f,4.55f,2.6f),V(-2.2f,4.55f,2.6f),.06f,gold);
        // Bed on the right.
        Box("Bed frame",V(3.1f,.52f,1.8f),V(2.8f,.35f,2.65f),wood);
        Ball("Upholstered headboard",V(3.1f,1.35f,2.78f),V(3.05f,2.3f,.35f),Mat("Upholstery","#BE946E"));
        Box("Mattress",V(3.1f,.82f,1.65f),V(2.68f,.32f,2.62f),cream);
        Box("Duvet",V(3.1f,1.01f,1.12f),V(2.72f,.30f,1.72f),Mat("Duvet moss","#71846B"));
        for(int i=0;i<2;i++) Ball("Pillow",V(2.47f+i*1.22f,1.12f,2.36f),V(1.10f,.30f,.65f),white);
        Box("Bed runner",V(3.1f,1.18f,.67f),V(2.75f,.06f,.46f),gold);
        // A rug and vanity chair.
        Ball("Woven oval rug",V(0,.03f,-.5f),V(5.8f,.035f,3.0f),Mat("Rug","#B3BA92"));
        Ball("Chair back",V(0,1.3f,1.06f),V(1.42f,1.85f,.30f),Mat("Chair velvet","#425D4D"));
        Ball("Chair seat",V(0,.73f,.70f),V(1.40f,.25f,1.15f),green);
        for(int i=0;i<4;i++) Rod("Chair leg",V((i%2-.5f)*.9f,.08f,.3f+(i/2)*.7f),V((i%2-.5f)*.8f,.7f,.35f+(i/2)*.6f),.08f,gold);
        // Teacher in robe. Rounded toy-like geometry with modeled face and swept hair.
        Ball("Bathrobe body",V(0,1.53f,.43f),V(1.23f,1.35f,.76f),cream,actor);
        Ball("Neck",V(0,2.15f,.40f),V(.40f,.46f,.38f),skin,actor);
        Ball("Head",V(0,2.70f,.36f),V(1.05f,1.27f,.91f),skin,actor);
        Ball("Left ear",V(-.53f,2.66f,.36f),V(.20f,.31f,.18f),skin,actor);
        Ball("Right ear",V(.53f,2.66f,.36f),V(.20f,.31f,.18f),skin,actor);
        Ball("Nose",V(0,2.62f,-.11f),V(.17f,.19f,.19f),skin,actor);
        for(int i=0;i<2;i++){
            float x=i==0?-.235f:.235f;
            Ball("Eye white",V(x,2.77f,-.043f),V(.24f,.155f,.065f),white,actor);
            Ball("Iris",V(x+.018f,2.77f,-.080f),V(.098f,.118f,.032f),dark,actor);
            Ball("Eye sparkle",V(x+.033f,2.80f,-.10f),V(.032f,.035f,.015f),white,actor);
            var brow=Ball("Expressive brow",V(x,2.94f,-.015f),V(.28f,.064f,.05f),dark,actor);brow.transform.localRotation=Quaternion.Euler(0,0,i==0?-9:12);
            Ball("Party blush",V(x*1.5f,2.54f,-.019f),V(.17f,.075f,.03f),pink,actor);
        }
        Curve("Half smile",new[]{V(-.18f,2.40f,-.048f),V(-.08f,2.36f,-.09f),V(.04f,2.36f,-.09f),V(.18f,2.43f,-.048f)},.025f,Mat("Lip","#934F48"),actor);
        // Hair crown plus directional fringe locks, each independently modeled.
        Ball("Hair back",V(0,3.04f,.58f),V(1.13f,.91f,.69f),dark,actor);
        for(int i=0;i<7;i++) {
            var g=Ball("Swept fringe lock",V(-.43f+i*.13f,3.14f+(i%3)*.075f,.13f),V(.29f,.42f,.40f),i%2==0?dark:Mat("Hair highlight","#44312C"),actor);
            g.transform.localRotation=Quaternion.Euler(-15,0,-33);
        }
        Ball("Left sideburn",V(-.48f,2.94f,.35f),V(.14f,.47f,.36f),dark,actor);
        Ball("Right sideburn",V(.48f,2.94f,.35f),V(.14f,.47f,.36f),dark,actor);
        var ring=Shape("Gold earring",PrimitiveType.Cylinder,V(.56f,2.48f,.30f),V(.10f,.024f,.10f),gold,actor);ring.transform.localRotation=Quaternion.Euler(90,0,0);
        Rod("Robe lapel left",V(-.40f,2.0f,.05f),V(.08f,1.36f,-.01f),.20f,white,actor);
        Rod("Robe lapel right",V(.39f,2.0f,.05f),V(.02f,1.48f,-.04f),.20f,white,actor);
        // Bent arm supports cheek, other arm rests on the table.
        Rod("Left robe sleeve",V(-.48f,1.91f,.45f),V(-.88f,1.49f,-.05f),.42f,cream,actor);
        Rod("Raised forearm",V(-.88f,1.56f,-.08f),V(-.60f,2.38f,-.02f),.23f,skin,actor);
        Ball("Cheek resting hand",V(-.49f,2.44f,.0f),V(.23f,.33f,.22f),skin,actor);
        Rod("Right robe sleeve",V(.48f,1.91f,.43f),V(.83f,1.43f,-.11f),.43f,cream,actor);
        Rod("Resting forearm",V(.83f,1.45f,-.12f),V(.43f,1.49f,-.57f),.25f,skin,actor);
        Ball("Resting hand",V(.34f,1.50f,-.62f),V(.34f,.14f,.23f),skin,actor);
        // Vanity: open lower section avoids hiding the entire room.
        Box("Vanity tabletop",V(0,1.37f,-.45f),V(4.25f,.19f,1.18f),wood,props);
        Box("Vanity brass edging",V(0,1.34f,-1.05f),V(4.28f,.055f,.035f),gold,props);
        for(int i=0;i<2;i++) {
            float x=i==0?-1.86f:1.86f;
            Box("Vanity leg",V(x,.66f,-.43f),V(.12f,1.30f,.80f),green,props);
            Box("Drawer face",V(x*.55f,1.14f,-.96f),V(1.59f,.27f,.12f),wood,props);
            Rod("Drawer handle",V(x*.55f-.17f,1.14f,-1.04f),V(x*.55f+.17f,1.14f,-1.04f),.035f,gold,props);
        }
        Bottle(-1.55f,-.45f,.61f,Mat("Amber glass","#986333",.7f),"Generic amber bottle");
        Bottle(-1.20f,-.62f,.44f,Mat("Lotus green","#A8B797",.6f),"Generic green bottle");
        Shape("Folded towel",PrimitiveType.Cube,V(1.18f,1.53f,-.68f),V(.58f,.14f,.37f),cream,props);
        // Oval vanity mirror at left.
        Ball("Mirror brass frame",V(-2.1f,2.20f,.67f),V(1.18f,1.48f,.10f),gold,props);
        Ball("Mirror blue reflection",V(-2.1f,2.20f,.60f),V(1.06f,1.36f,.035f),Mat("Mirror silver","#AFC9CA",.92f),props);
        Rod("Mirror stand",V(-2.1f,1.42f,.68f),V(-2.1f,1.7f,.68f),.08f,gold,props);
        Plant(-4.5f,0,.5f,1.3f);Plant(4.7f,0,.5f,1.0f);
        // Warm mushroom lamp on the bedside cabinet.
        Box("Bedside cabinet",V(4.75f,.65f,2.15f),V(.8f,1.2f,.9f),wood);
        Rod("Lamp stem",V(4.75f,1.27f,2.15f),V(4.75f,1.92f,2.15f),.09f,gold);
        Ball("Lamp shade",V(4.75f,1.97f,2.15f),V(1.0f,.55f,.8f),Mat("Lamp shade glow","#F3C987",.2f,.6f));
        // Clock, framed prints and a phone provide the story without gameplay UI.
        Box("Clock frame",V(2.0f,3.58f,3.0f),V(1.7f,.68f,.15f),wood);
        Box("Clock face",V(2.0f,3.58f,2.90f),V(1.53f,.52f,.03f),green);
        Label("Clock 23:00","23:00",V(2.0f,3.59f,2.86f),.052f,new Color(.9f,1,.7f),room);
        for(int i=0;i<2;i++){
            Box("Print frame",V(-1.5f+i*1.45f,3.8f,3.03f),V(.82f,1.04f,.13f),gold);
            Box("Print paper",V(-1.5f+i*1.45f,3.8f,2.94f),V(.72f,.94f,.02f),cream);
            var l=Ball("Botanical print",V(-1.5f+i*1.45f,3.8f,2.91f),V(.32f,.58f,.015f),sage);l.transform.localRotation=Quaternion.Euler(0,0,25-i*40);
        }
        var phone=new GameObject("Phone — tomorrow reminder").transform;phone.SetParent(props);phone.position=V(1.6f,1.96f,-.35f);phone.localRotation=Quaternion.Euler(12,0,-6);
        Box("Phone case",Vector3.zero,V(.41f,.76f,.055f),dark,phone);
        Box("Phone screen",V(0,0,-.035f),V(.35f,.68f,.012f),green,phone);
        Label("Reminder","MAI CÓ\nTIẾT DẠY",V(0,0,-.047f),.012f,new Color(1,.92f,.72f),phone);
        // Real lights, soft shadows, URP and restrained post processing.
        RenderSettings.ambientMode=AmbientMode.Flat;RenderSettings.ambientLight=new Color(.50f,.57f,.63f);
        var ambient=new SphericalHarmonicsL2();ambient.AddAmbientLight(new Color(.40f,.44f,.48f));RenderSettings.ambientProbe=ambient;
        var lightGo=new GameObject("Moonlight · soft key");var key=lightGo.AddComponent<Light>();key.type=LightType.Directional;key.color=new Color(1,.87f,.73f);key.intensity=2.2f;key.shadows=LightShadows.Soft;lightGo.transform.rotation=Quaternion.Euler(43,-32,0);RenderSettings.sun=key;
        var fillGo=new GameObject("Vanity warm fill");var fill=fillGo.AddComponent<Light>();fill.type=LightType.Point;fill.color=new Color(1,.70f,.40f);fill.intensity=9;fill.range=8;fillGo.transform.position=V(-2,3,-3);
        var lampGo=new GameObject("Bedside lamp light");var lamp=lampGo.AddComponent<Light>();lamp.type=LightType.Point;lamp.color=new Color(1,.60f,.22f);lamp.intensity=4;lamp.range=4;lampGo.transform.position=V(4.6f,2,1.8f);
        var camGo=new GameObject("Main Camera · locked review framing");camGo.tag="MainCamera";var cam=camGo.AddComponent<Camera>();
        cam.orthographic=true;cam.orthographicSize=3.12f;cam.transform.position=V(0,4.1f,-10.5f);cam.transform.LookAt(V(0,2.05f,.65f));cam.backgroundColor=new Color(.10f,.18f,.17f);cam.clearFlags=CameraClearFlags.SolidColor;cam.allowHDR=true;
        var data=cam.GetUniversalAdditionalCameraData();data.renderPostProcessing=true;data.antialiasing=AntialiasingMode.SubpixelMorphologicalAntiAliasing;data.volumeLayerMask=1;
        var pipeline=AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Settings/Mobile_RPAsset.asset");
        if(!pipeline)throw new Exception("Missing template URP asset");pipeline.supportsHDR=true;
        pipeline.mainLightShadowmapResolution=4096;pipeline.shadowDistance=22;pipeline.shadowCascadeCount=2;
        key.shadowBias=.025f;key.shadowNormalBias=.03f;
        QualitySettings.SetQualityLevel(0);QualitySettings.renderPipeline=pipeline;GraphicsSettings.defaultRenderPipeline=pipeline;
        var profile=ScriptableObject.CreateInstance<VolumeProfile>();var tone=profile.Add<Tonemapping>(true);tone.mode.value=TonemappingMode.ACES;
        var bloom=profile.Add<Bloom>(true);bloom.intensity.value=.25f;bloom.threshold.value=1;
        var vignette=profile.Add<Vignette>(true);vignette.intensity.value=.17f;
        string profilePath=Root+"/BedroomPost.asset";AssetDatabase.DeleteAsset(profilePath);AssetDatabase.CreateAsset(profile,profilePath);
        var volume=new GameObject("04 · Warm evening grade").AddComponent<Volume>();volume.isGlobal=true;volume.sharedProfile=profile;
        PlayerSettings.defaultScreenWidth=1600;PlayerSettings.defaultScreenHeight=900;PlayerSettings.runInBackground=true;
        EditorSceneManager.SaveScene(scene,"Assets/Scenes/BedroomReview.unity");
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene("Assets/Scenes/BedroomReview.unity",true)};
        AssetDatabase.SaveAssets();Selection.activeGameObject=camGo;
        Debug.Log("STAGE1_BUILT: bedroom, original character, fixed camera. No gameplay added.");
    }
    public static void Capture()
    {
        var cam=Camera.main;if(!cam)throw new Exception("Missing main camera");
        var rt=new RenderTexture(1600,900,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);rt.Create();
        GL.sRGBWrite=true;
        var request=new RenderPipeline.StandardRequest { destination=rt };
        // Warm the camera and color-grading LUT before reading the final target.
        for(int i=0;i<4;i++)RenderPipeline.SubmitRenderRequest(cam,request);
        RenderPipeline.SubmitRenderRequest(cam,request);RenderTexture.active=rt;
        var tex=new Texture2D(1600,900,TextureFormat.RGB24,false);tex.ReadPixels(new Rect(0,0,1600,900),0,0);tex.Apply();
        string output=Path.GetFullPath(Path.Combine(Application.dataPath,"../../Docs/Design/Stage1"));
        Directory.CreateDirectory(output);
        File.WriteAllBytes(Path.Combine(output,"bedroom-camera.png"),tex.EncodeToPNG());
        RenderTexture.active=null;cam.targetTexture=null;UnityEngine.Object.DestroyImmediate(tex);UnityEngine.Object.DestroyImmediate(rt);
        Debug.Log("STAGE1_CAPTURED");
    }
    public static void BuildAndCapture()
    {
        ShaderUtil.allowAsyncCompilation=false;
        Build();
        int frames=0;
        EditorApplication.CallbackFunction tick=null;
        tick=()=>{
            if(++frames<20)return;
            EditorApplication.update-=tick;
            try { Capture(); EditorApplication.Exit(0); }
            catch(Exception ex){Debug.LogException(ex);EditorApplication.Exit(1);}
        };
        EditorApplication.update+=tick;
    }
}
