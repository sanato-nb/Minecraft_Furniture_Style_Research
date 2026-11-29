package van001;
import java.lang.reflect.*;
import java.util.*;
import org.joml.*;
public class Van001Oracle {
    static Class<?> cls(String n) throws Exception {return Class.forName(n);}
    static Object call(Class<?> k,String n,Class<?>[] args,Object o,Object... v)throws Exception {
        Method m=k.getDeclaredMethod(n,args);m.setAccessible(true);return m.invoke(o,v);
    }
    static String vec(Vector3fc v){return v.x()+","+v.y()+","+v.z();}
    static String mat(Matrix4fc m){
        StringJoiner s=new StringJoiner(",");
        for(int col=0;col<3;col++)for(int row=0;row<3;row++)s.add(Float.toString(m.get(col,row)));
        return s.toString();
    }
    public static void main(String[] args)throws Exception{
        Class<?> g=cls("g"),f=cls("f"),inm=cls("inm"),iz=cls("iz"),ioc=cls("ioc"),i=cls("i"),hqi=cls("hqi"),hqc=cls("hqc"),rect=cls("hqc$b"),hoa=cls("hoa"),corner=cls("hoa$b");
        Vector3f lo=new Vector3f(2,3,5),hi=new Vector3f(9,11,14);
        for(Object dir:iz.getEnumConstants()){
            String name=((Enum<?>)dir).name().toLowerCase(Locale.ROOT);
            Object uv=call(hqi,"a",new Class<?>[]{Vector3fc.class,Vector3fc.class,iz},null,lo,hi,dir);
            Object face=call(hoa,"a",new Class<?>[]{iz},null,dir);
            for(int n=0;n<4;n++){
                Object c=call(hoa,"a",new Class<?>[]{int.class},face,n);
                Vector3fc pos=(Vector3fc)call(corner,"a",new Class<?>[]{Vector3fc.class,Vector3fc.class},c,lo,hi);
                for(int rot:new int[]{0,90,180,270}){
                    Object gr=call(g,"a",new Class<?>[]{int.class},null,rot);
                    float u=(float)call(hqc,"a",new Class<?>[]{rect,g,int.class},null,uv,gr,n);
                    float v=(float)call(hqc,"b",new Class<?>[]{rect,g,int.class},null,uv,gr,n);
                    System.out.println("FACE\t"+name+"\t"+rot+"\t"+n+"\t"+vec(pos)+"\t"+u+","+v);
                }
            }
        }
        for(int x:new int[]{0,90,180,270})for(int y:new int[]{0,90,180,270}){
            Object gx=call(g,"a",new Class<?>[]{int.class},null,x),gy=call(g,"a",new Class<?>[]{int.class},null,y);
            Object group=call(g,"a",new Class<?>[]{g,g},null,gx,gy);
            Object state=call(inm,"a",new Class<?>[]{f},null,group);
            Object transform=call(inm,"a",new Class<?>[]{},state);
            Matrix4fc matrix=(Matrix4fc)call(i,"c",new Class<?>[]{},transform);
            Object locked=call(inm,"b",new Class<?>[]{},state);
            for(Object dir:iz.getEnumConstants()){
                String name=((Enum<?>)dir).name().toLowerCase(Locale.ROOT);
                Matrix4fc uv=(Matrix4fc)call(ioc,"b",new Class<?>[]{iz},locked,dir);
                System.out.println("STATE\t"+x+"\t"+y+"\t"+name+"\t"+mat(matrix)+"\t"+mat(uv));
            }
        }
        // Inspect the element rotation record and call the official codec, if it can be initialized.
        // This intentionally does not launch Minecraft or call its main/bootstrap.
        Class<?> hqd=cls("hqd");
        Class<?> codec=cls("com.mojang.serialization.Codec"),ops=cls("com.mojang.serialization.DynamicOps");
        Object jsonops=cls("com.mojang.serialization.JsonOps").getField("INSTANCE").get(null);
        Method parse=codec.getMethod("parse",ops,Object.class);
        Field field=null;
        for(Field ff:hqd.getDeclaredFields())if(Modifier.isStatic(ff.getModifiers())&&codec.isAssignableFrom(ff.getType())){field=ff;break;}
        if(field==null){System.out.println("ELEMENT_HOLD\tno codec");return;}
        field.setAccessible(true);Object cd=field.get(null);
        Class<?> parser=cls("com.google.gson.JsonParser");Method json=parser.getMethod("parseString",String.class);
        for(String axis:new String[]{"x","y","z"})for(double angle:new double[]{-45,-22.5,0,22.5,45})for(boolean rescale:new boolean[]{false,true}){
            String j="{\"origin\":[2,3,5],\"axis\":\""+axis+"\",\"angle\":"+angle+",\"rescale\":"+rescale+"}";
            try{
                Object dr=parse.invoke(cd,jsonops,json.invoke(null,j));
                Object value=((Optional<?>)cls("com.mojang.serialization.DataResult").getMethod("result").invoke(dr)).orElseThrow();
                Matrix4fc m=(Matrix4fc)call(hqd,"d",new Class<?>[]{},value);
                Vector3fc origin=(Vector3fc)call(hqd,"a",new Class<?>[]{},value);
                System.out.println("ELEMENT\t"+axis+"\t"+angle+"\t"+rescale+"\t"+vec(origin)+"\t"+mat(m));
            }catch(Exception ex){System.out.println("ELEMENT_HOLD\t"+axis+"\t"+angle+"\t"+rescale+"\t"+ex.getClass().getSimpleName());}
        }
    }
}
