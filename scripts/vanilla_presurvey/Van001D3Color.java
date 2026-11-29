package van001;
import java.lang.reflect.*;
import java.nio.file.*;
public class Van001D3Color {
    public static void main(String[] args)throws Exception{
        Class<?> cl=Class.forName(args[0]);Method m=cl.getDeclaredMethod(args[1],int.class,int.class);m.setAccessible(true);
        for(String line:Files.readAllLines(Path.of(args[2]))){
            String[] q=line.split("\t");
            int a=(int)Long.parseUnsignedLong(q[0]),b=(int)Long.parseUnsignedLong(q[1]);
            int v=(int)m.invoke(null,a,b);
            System.out.println("MUL\t"+q[0]+"\t"+q[1]+"\t"+Integer.toUnsignedString(v));
        }
    }
}
