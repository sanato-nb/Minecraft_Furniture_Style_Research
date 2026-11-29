package van001;
import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;
import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;
import com.google.gson.*;
public class Van001D2 {
    static Class<?> cls(String n)throws Exception{return Class.forName(n);}
    static Object call(Class<?> k,String n,Class<?>[] args,Object obj,Object... v)throws Exception{
        Method m=k.getDeclaredMethod(n,args);m.setAccessible(true);return m.invoke(obj,v);
    }
    static Path root=Path.of("1.21.11/assets");
    static Path resource(String s,String folder,String ext){
        String[] q=s.split(":",2);return root.resolve(q.length==2?q[0]:"minecraft").resolve(folder).resolve(q[q.length-1]+ext);
    }
    static JsonObject read(Path p)throws Exception{return JsonParser.parseString(Files.readString(p)).getAsJsonObject();}
    public static void main(String[] args)throws Exception{
        Class<?> slots=cls("hqp"),data=cls("hqp$a"),resolver=cls("hqp$c"),debug=cls("iny"),face=cls("hqc"),deser=cls("hqc$a"),material=cls("ins");
        Constructor<?> dc=deser.getDeclaredConstructor();dc.setAccessible(true);Object parser=dc.newInstance();
        List<String> models=Files.readAllLines(Path.of(args[0]));
        for(String model:models){
            Path p=resource(model,"models",".json");Set<Path> seen=new HashSet<>();JsonArray elements=null;
            Object rr=resolver.getDeclaredConstructor().newInstance();
            while(Files.exists(p)){
                if(!seen.add(p))throw new IllegalStateException("cycle "+p);
                JsonObject j=read(p);
                if(elements==null&&j.has("elements"))elements=j.getAsJsonArray("elements");
                if(j.has("textures")){
                    Object raw=call(slots,"a",new Class<?>[]{JsonObject.class},null,j.getAsJsonObject("textures"));
                    call(resolver,"a",new Class<?>[]{data},rr,raw);
                }
                if(!j.has("parent"))break;
                p=resource(j.get("parent").getAsString(),"models",".json");
            }
            if(elements==null)continue;
            Object dbg=Proxy.newProxyInstance(debug.getClassLoader(),new Class<?>[]{debug},(o,m,v)->{
                if(m.getName().equals("debugName")||m.getName().equals("toString"))return model;
                throw new UnsupportedOperationException(m.getName());
            });
            Object resolved=call(resolver,"a",new Class<?>[]{debug},rr,dbg);
            for(int i=0;i<elements.size();i++){
                JsonObject fs=elements.get(i).getAsJsonObject().getAsJsonObject("faces");if(fs==null)continue;
                for(var ent:fs.entrySet()){
                    Object f=call(deser,"a",new Class<?>[]{JsonElement.class,Type.class,JsonDeserializationContext.class},parser,ent.getValue(),face,null);
                    String key=(String)call(face,"c",new Class<?>[]{},f);
                    Object mat=call(slots,"a",new Class<?>[]{String.class},resolved,key);
                    String result=mat==null?"UNRESOLVED":call(material,"b",new Class<?>[]{},mat).toString();
                    System.out.println("BIND\t"+model+"\t"+i+"\t"+ent.getKey()+"\t"+key+"\t"+result);
                }
            }
        }
        for(String[] pair:new String[][]{{"dwm","grass"},{"dwk","foliage"},{"dwd","dry_foliage"}}){
            Path p=root.resolve("minecraft/textures/colormap/"+pair[1]+".png");
            if(!Files.exists(p)){System.out.println("COLOR_HOLD\t"+pair[1]);continue;}
            BufferedImage im=ImageIO.read(p.toFile());if(im.getWidth()!=256||im.getHeight()!=256)throw new IllegalStateException("colormap dimensions");
            int[] pixels=im.getRGB(0,0,256,256,null,0,256);
            Class<?> cl=cls(pair[0]);call(cl,"a",new Class<?>[]{int[].class},null,(Object)pixels);
            for(double t:new double[]{0,.125,.25,.5,.75,1})for(double h:new double[]{0,.125,.25,.5,.75,1}){
                int color=(int)call(cl,"a",new Class<?>[]{double.class,double.class},null,t,h);
                System.out.println("COLOR\t"+pair[1]+"\t"+t+"\t"+h+"\t"+Integer.toUnsignedString(color));
            }
        }
    }
}
