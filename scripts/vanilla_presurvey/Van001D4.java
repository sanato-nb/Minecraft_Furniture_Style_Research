package van001;
import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;
import org.joml.Vector3fc;
import org.joml.Vector3f;
public class Van001D4 {
    static Method method(Class<?> c,String n,Class<?>... t)throws Exception{Method m=c.getDeclaredMethod(n,t);m.setAccessible(true);return m;}
    static Constructor<?> ctor(Class<?> c,Class<?>... t)throws Exception{Constructor<?> m=c.getDeclaredConstructor(t);m.setAccessible(true);return m;}
    static Field field(Class<?> c,String n)throws Exception{Field f=c.getDeclaredField(n);f.setAccessible(true);return f;}
    public static void main(String[] args)throws Exception{
        Class<?> hqi=Class.forName("hqi"),dir=Class.forName("iz");
        Method facing=method(hqi,"a",Vector3fc[].class),winding=method(hqi,"a",Vector3fc[].class,long[].class,dir);
        System.out.println("DIRECTION_ORDER\t"+String.join("\t",Arrays.stream(dir.getEnumConstants()).map(x->((Enum<?>)x).name().toLowerCase(Locale.ROOT)).toList()));
        for(String line:Files.readAllLines(Path.of(args[0]))){
            String[] q=line.split("\t");String[] x=q[2].split(",");Vector3fc[] v=new Vector3fc[4];
            for(int i=0;i<4;i++)v[i]=new Vector3f(Float.parseFloat(x[3*i]),Float.parseFloat(x[3*i+1]),Float.parseFloat(x[3*i+2]));
            Object d=facing.invoke(null,(Object)v);String result=d==null?"NULL":((Enum<?>)d).name().toLowerCase(Locale.ROOT);
            long[] markers={11,22,33,44};String order="-";
            if(d!=null&&q[1].equals("1")){
                winding.invoke(null,v,markers,d);
                order=markers[0]+","+markers[1]+","+markers[2]+","+markers[3];
            }
            System.out.println("FACE\t"+q[0]+"\t"+result+"\t"+order);
        }
        Class<?> outer=Class.forName("ilk"),anim=Class.forName("ilk$a"),entry=Class.forName("ilk$c"),state=Class.forName("ilk$b");
        Constructor<?> ec=ctor(entry,int.class,int.class);
        Constructor<?> ac=ctor(anim,outer,List.class,int.class,boolean.class);
        Class<?> map=Class.forName("it.unimi.dsi.fastutil.ints.Int2ObjectMap"),slice=Class.forName("com.mojang.blaze3d.buffers.GpuBufferSlice");
        Constructor<?> sc=ctor(state,outer,anim,map,Array.newInstance(slice,0).getClass());
        Method tick=method(state,"a");
        Field ordinal=field(state,"a"),elapsed=field(state,"b");
        for(String line:Files.readAllLines(Path.of(args[1]))){
            String[] q=line.split("\t");List<Object> frames=new ArrayList<>();List<Integer> durations=new ArrayList<>();List<Integer> indices=new ArrayList<>();
            for(String pair:q[1].split(",")){String[] v=pair.split(":");int i=Integer.parseInt(v[0]),t=Integer.parseInt(v[1]);frames.add(ec.newInstance(i,t));indices.add(i);durations.add(t);}
            Object an=ac.newInstance(null,frames,1,true);Object st=sc.newInstance(null,an,null,null);
            int total=durations.stream().mapToInt(Integer::intValue).sum();
            for(int t=0;t<=total;t++){
                int i=ordinal.getInt(st),e=elapsed.getInt(st);
                // quantization expression transcribed from official render method bytecode.
                int p=(int)(((float)e/(float)durations.get(i))*1000f);
                System.out.println("TICK\t"+q[0]+"\t"+t+"\t"+i+"\t"+e+"\t"+indices.get(i)+"\t"+p);
                tick.invoke(st);
            }
        }
    }
}
