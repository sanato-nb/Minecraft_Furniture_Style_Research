package van001;
import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;
import com.google.gson.*;
import org.joml.*;
public class Van001Vertices {
    static final Map<String,JsonObject> cache=new HashMap<>();
    static JsonObject doc(String p)throws Exception {
        if(!cache.containsKey(p))cache.put(p,JsonParser.parseString(Files.readString(Path.of(p))).getAsJsonObject());
        return cache.get(p);
    }
    static String modelPath(String name){
        String[] p=name.split(":",2);
        return "1.21.11/assets/"+(p.length==2?p[0]:"minecraft")+"/models/"+p[p.length-1]+".json";
    }
    static int integer(JsonObject o,String k){return o.has(k)?o.get(k).getAsInt():0;}
    static Vector3f vec(JsonArray a){return new Vector3f(a.get(0).getAsFloat(),a.get(1).getAsFloat(),a.get(2).getAsFloat());}
    static String str(Vector3fc v){return v.x()+","+v.y()+","+v.z();}
    public static void main(String[] args)throws Exception{
        Class<?> g=Class.forName("g"),f=Class.forName("f"),inm=Class.forName("inm"),iz=Class.forName("iz"),i=Class.forName("i"),hqi=Class.forName("hqi"),hoa=Class.forName("hoa"),corner=Class.forName("hoa$b"),hqd=Class.forName("hqd"),strategy=Class.forName("hqd$b"),euler=Class.forName("hqd$a");
        Method quarter=Van001D4.method(g,"a",int.class),group=Van001D4.method(g,"a",g,g),state=Van001D4.method(inm,"a",f),trans=Van001D4.method(inm,"a"),matrix=Van001D4.method(i,"c"),identity=Van001D4.method(i,"a"),face=Van001D4.method(hoa,"a",iz),pick=Van001D4.method(hoa,"a",int.class),point=Van001D4.method(corner,"a",Vector3fc.class,Vector3fc.class),rotate=Van001D4.method(hqi,"a",Vector3f.class,Vector3fc.class,Matrix4fc.class),facing=Van001D4.method(hqi,"a",Vector3fc[].class);
        Method elemMatrix=Van001D4.method(hqd,"d"),elemPivot=Van001D4.method(hqd,"a");
        Constructor<?> rotation=Van001D4.ctor(euler,float.class,float.class,float.class),element=Van001D4.ctor(hqd,Vector3fc.class,strategy,boolean.class);
        Vector3fc center=(Vector3fc)Van001D4.field(hqi,"a").get(null);
        for(String line:Files.readAllLines(Path.of(args[0]))){
            String[] q=line.split("\t");JsonObject st=doc(q[1]);int ri=Integer.parseInt(q[2]),oi=Integer.parseInt(q[3]);
            JsonElement opt;
            if(st.has("variants"))opt=new ArrayList<>(st.getAsJsonObject("variants").entrySet()).get(ri).getValue();
            else opt=st.getAsJsonArray("multipart").get(ri).getAsJsonObject().get("apply");
            JsonObject o=(opt.isJsonArray()?opt.getAsJsonArray().get(oi):opt).getAsJsonObject();
            if(!opt.isJsonArray()&&oi!=0)throw new IllegalArgumentException("option");
            String p=modelPath(o.get("model").getAsString());Set<String> seen=new HashSet<>();JsonObject model;
            while(true){if(!seen.add(p))throw new IllegalArgumentException("cycle");model=doc(p);if(model.has("elements"))break;p=modelPath(model.get("parent").getAsString());}
            if(!p.equals(q[4]))throw new IllegalArgumentException("provider");
            JsonObject e=model.getAsJsonArray("elements").get(Integer.parseInt(q[5])).getAsJsonObject();
            String faceName=q[6];if(!e.getAsJsonObject("faces").has(faceName))throw new IllegalArgumentException("face");
            Object direction=Arrays.stream(iz.getEnumConstants()).filter(z->((Enum<?>)z).name().equalsIgnoreCase(faceName)).findFirst().orElseThrow();
            Object faceData=face.invoke(null,direction);
            int x=integer(o,"x"),y=integer(o,"y");
            if(x!=Integer.parseInt(q[7])||y!=Integer.parseInt(q[8]))throw new IllegalArgumentException("state");
            Object t=trans.invoke(state.invoke(null,group.invoke(null,quarter.invoke(null,x),quarter.invoke(null,y))));
            Object er=null;
            if(e.has("rotation")){
                JsonObject rr=e.getAsJsonObject("rotation");String axis=rr.get("axis").getAsString();float angle=rr.get("angle").getAsFloat();
                er=element.newInstance(vec(rr.getAsJsonArray("origin")).div(16f),rotation.newInstance(axis.equals("x")?angle:0f,axis.equals("y")?angle:0f,axis.equals("z")?angle:0f),rr.has("rescale")&&rr.get("rescale").getAsBoolean());
            }
            Vector3fc[] vertices=new Vector3fc[4];StringJoiner output=new StringJoiner(",");
            for(int j=0;j<4;j++){
                Vector3f v=((Vector3f)point.invoke(pick.invoke(faceData,j),vec(e.getAsJsonArray("from")),vec(e.getAsJsonArray("to")))).div(16f);
                if(er!=null)rotate.invoke(null,v,elemPivot.invoke(er),elemMatrix.invoke(er));
                if(t!=identity.invoke(null))rotate.invoke(null,v,center,matrix.invoke(t));
                vertices[j]=v;output.add(str(v));
            }
            Object actual=facing.invoke(null,(Object)vertices);
            System.out.println("VERTEX\t"+q[0]+"\t"+(actual==null?"NULL":((Enum<?>)actual).name().toLowerCase(Locale.ROOT))+"\t"+output);
        }
    }
}
